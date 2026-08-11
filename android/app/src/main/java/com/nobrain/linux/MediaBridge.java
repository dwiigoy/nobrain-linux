package com.nobrain.linux;

import android.Manifest;
import android.app.Service;
import android.content.pm.PackageManager;
import android.graphics.ImageFormat;
import android.graphics.Rect;
import android.hardware.camera2.CameraAccessException;
import android.hardware.camera2.CameraCaptureSession;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraDevice;
import android.hardware.camera2.CameraManager;
import android.hardware.camera2.CaptureRequest;
import android.media.AudioFormat;
import android.media.AudioRecord;
import android.media.Image;
import android.media.ImageReader;
import android.media.MediaRecorder;
import android.os.Handler;
import android.os.HandlerThread;
import android.util.Log;
import android.util.Range;

import java.io.File;
import java.io.FileWriter;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.ByteBuffer;
import java.util.Collections;
import java.util.concurrent.atomic.AtomicReference;

/** Bridges Android media APIs into the persistent Linux guest. */
final class MediaBridge {
    private static final String TAG = "NoBrainMedia";
    private static final int AUDIO_RATE = 44100;
    private static final int CAMERA_WIDTH = 640;
    private static final int CAMERA_HEIGHT = 480;
    private static final int CAMERA_FPS = 15;

    private final Service service;
    private final File diagnosticFile;
    private final AtomicReference<byte[]> latestFrame = new AtomicReference<>();
    private volatile boolean running;
    private volatile AudioRecord audioRecord;
    private volatile CameraDevice cameraDevice;
    private volatile CameraCaptureSession cameraSession;
    private volatile ImageReader imageReader;
    private HandlerThread cameraThread;
    private Handler cameraHandler;
    private Range<Integer> cameraFpsRange;
    private volatile int cameraRotationDegrees;
    private Thread microphoneThread;
    private Thread cameraWriterThread;
    private int lastPermissionMask = -1;
    private volatile boolean firstCameraFrameLogged;

    MediaBridge(Service service) {
        this.service = service;
        diagnosticFile = new File(ProotManager.getDataDir(service),
            "tmp/nobrain-android-media.log");
        diagnostic("MediaBridge Build 185 initialized");
    }

    synchronized void start() {
        boolean microphoneGranted = service.checkSelfPermission(Manifest.permission.RECORD_AUDIO)
            == PackageManager.PERMISSION_GRANTED;
        boolean cameraGranted = service.checkSelfPermission(Manifest.permission.CAMERA)
            == PackageManager.PERMISSION_GRANTED;
        int permissionMask = (microphoneGranted ? 1 : 0) | (cameraGranted ? 2 : 0);
        if (permissionMask != lastPermissionMask) {
            lastPermissionMask = permissionMask;
            diagnostic("permissions microphone=" + microphoneGranted + " camera=" + cameraGranted);
        }
        if (permissionMask == 0) return;
        running = true;
        if (microphoneGranted && (microphoneThread == null || !microphoneThread.isAlive())) {
            microphoneThread = new Thread(this::runMicrophone, "nobrain-microphone");
            microphoneThread.start();
            diagnostic("microphone bridge thread started");
        }
        if (cameraGranted && (cameraWriterThread == null || !cameraWriterThread.isAlive())) {
            cameraWriterThread = new Thread(this::runCameraWriter, "nobrain-camera-writer");
            cameraWriterThread.start();
            diagnostic("camera writer thread started");
        }
        if (cameraGranted && (cameraThread == null || !cameraThread.isAlive())) {
            startCamera();
        }
    }

    synchronized void stop() {
        running = false;
        try { if (cameraSession != null) cameraSession.close(); } catch (Exception ignored) {}
        try { if (cameraDevice != null) cameraDevice.close(); } catch (Exception ignored) {}
        try { if (imageReader != null) imageReader.close(); } catch (Exception ignored) {}
        try { if (audioRecord != null) audioRecord.stop(); } catch (Exception ignored) {}
        try { if (audioRecord != null) audioRecord.release(); } catch (Exception ignored) {}
        cameraSession = null;
        cameraDevice = null;
        imageReader = null;
        audioRecord = null;
        if (microphoneThread != null) microphoneThread.interrupt();
        if (cameraWriterThread != null) cameraWriterThread.interrupt();
        if (cameraThread != null) cameraThread.quitSafely();
    }

    private void runMicrophone() {
        int minimum = AudioRecord.getMinBufferSize(AUDIO_RATE,
            AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT);
        int bufferSize = Math.max(8192, minimum * 2);
        while (running) {
            Socket socket = null;
            AudioRecord recorder = null;
            try {
                socket = new Socket();
                socket.connect(new InetSocketAddress("127.0.0.1", 4714), 2000);
                socket.setTcpNoDelay(true);
                recorder = new AudioRecord(MediaRecorder.AudioSource.MIC, AUDIO_RATE,
                    AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT,
                    bufferSize);
                if (recorder.getState() != AudioRecord.STATE_INITIALIZED)
                    throw new IllegalStateException("AudioRecord initialization failed");
                audioRecord = recorder;
                byte[] buffer = new byte[bufferSize / 2];
                OutputStream output = socket.getOutputStream();
                recorder.startRecording();
                Log.i(TAG, "Android microphone connected to PulseAudio");
                diagnostic("microphone connected to PulseAudio");
                while (running) {
                    int count = recorder.read(buffer, 0, buffer.length);
                    if (count > 0) output.write(buffer, 0, count);
                    else if (count < 0) throw new IllegalStateException("AudioRecord read=" + count);
                }
            } catch (Exception error) {
                if (running) {
                    Log.w(TAG, "microphone bridge reconnecting: " + error.getMessage());
                    diagnostic("microphone reconnect: " + error);
                }
            } finally {
                try { if (recorder != null) recorder.stop(); } catch (Exception ignored) {}
                try { if (recorder != null) recorder.release(); } catch (Exception ignored) {}
                if (audioRecord == recorder) audioRecord = null;
                try { if (socket != null) socket.close(); } catch (Exception ignored) {}
            }
            sleepRetry();
        }
    }

    private void startCamera() {
        cameraThread = new HandlerThread("nobrain-camera");
        cameraThread.start();
        cameraHandler = new Handler(cameraThread.getLooper());
        imageReader = ImageReader.newInstance(CAMERA_WIDTH, CAMERA_HEIGHT,
            ImageFormat.YUV_420_888, 2);
        imageReader.setOnImageAvailableListener(reader -> {
            Image image = null;
            try {
                image = reader.acquireLatestImage();
                if (image != null) {
                    latestFrame.set(rotateI420(toI420(image), CAMERA_WIDTH,
                        CAMERA_HEIGHT, cameraRotationDegrees));
                    if (!firstCameraFrameLogged) {
                        firstCameraFrameLogged = true;
                        diagnostic("first Android camera frame received");
                    }
                }
            } catch (Exception error) {
                Log.w(TAG, "camera frame conversion failed: " + error.getMessage());
                diagnostic("camera frame conversion failed: " + error);
            } finally {
                if (image != null) image.close();
            }
        }, cameraHandler);

        CameraManager manager = (CameraManager) service.getSystemService(Service.CAMERA_SERVICE);
        try {
            String selected = null;
            for (String id : manager.getCameraIdList()) {
                CameraCharacteristics characteristics = manager.getCameraCharacteristics(id);
                Integer facing = characteristics.get(CameraCharacteristics.LENS_FACING);
                if (selected == null) selected = id;
                if (facing != null && facing == CameraCharacteristics.LENS_FACING_FRONT) {
                    selected = id;
                    break;
                }
            }
            if (selected == null) throw new CameraAccessException(
                CameraAccessException.CAMERA_ERROR, "No Android camera found");
            CameraCharacteristics selectedCharacteristics =
                manager.getCameraCharacteristics(selected);
            publishCameraOrientation(selectedCharacteristics);
            diagnostic("opening Android camera id=" + selected);
            Range<Integer>[] ranges = selectedCharacteristics
                .get(CameraCharacteristics.CONTROL_AE_AVAILABLE_TARGET_FPS_RANGES);
            cameraFpsRange = chooseCameraFpsRange(ranges);
            manager.openCamera(selected, new CameraDevice.StateCallback() {
                @Override public void onOpened(CameraDevice camera) {
                    cameraDevice = camera;
                    diagnostic("Android camera opened");
                    createCameraSession(camera);
                }
                @Override public void onDisconnected(CameraDevice camera) {
                    diagnostic("Android camera disconnected");
                    camera.close();
                    cameraDevice = null;
                }
                @Override public void onError(CameraDevice camera, int error) {
                    Log.e(TAG, "Android camera error=" + error);
                    diagnostic("Android camera error=" + error);
                    camera.close();
                    cameraDevice = null;
                }
            }, cameraHandler);
        } catch (Exception error) {
            Log.e(TAG, "camera bridge start failed: " + error.getMessage());
            diagnostic("camera bridge start failed: " + error);
        }
    }

    /**
     * Publish the Camera2-to-display rotation for the guest GStreamer pipeline.
     * Camera2 YUV buffers stay in sensor coordinates; without this transform a
     * portrait device exposes a sideways PipeWire source. Rotating in the
     * pipeline (instead of CSS) also fixes photos, recordings, and WebRTC apps.
     */
    private void publishCameraOrientation(CameraCharacteristics characteristics) {
        Integer sensorValue = characteristics.get(CameraCharacteristics.SENSOR_ORIENTATION);
        Integer facingValue = characteristics.get(CameraCharacteristics.LENS_FACING);
        int sensorDegrees = sensorValue != null ? sensorValue : 0;
        int displayRotation = android.view.Surface.ROTATION_0;
        try {
            android.view.WindowManager windowManager = (android.view.WindowManager)
                service.getSystemService(Service.WINDOW_SERVICE);
            if (windowManager != null && windowManager.getDefaultDisplay() != null) {
                displayRotation = windowManager.getDefaultDisplay().getRotation();
            }
        } catch (Exception ignored) {}
        int displayDegrees;
        switch (displayRotation) {
            case android.view.Surface.ROTATION_90: displayDegrees = 90; break;
            case android.view.Surface.ROTATION_180: displayDegrees = 180; break;
            case android.view.Surface.ROTATION_270: displayDegrees = 270; break;
            default: displayDegrees = 0; break;
        }
        boolean front = facingValue != null
            && facingValue == CameraCharacteristics.LENS_FACING_FRONT;
        int outputRotation = front
            ? (sensorDegrees + displayDegrees) % 360
            : (sensorDegrees - displayDegrees + 360) % 360;
        cameraRotationDegrees = outputRotation;
        String flipMethod;
        switch (outputRotation) {
            case 90: flipMethod = "clockwise"; break;
            case 180: flipMethod = "rotate-180"; break;
            case 270: flipMethod = "counterclockwise"; break;
            default: flipMethod = "none"; break;
        }
        File rotationFile = new File(ProotManager.getDataDir(service),
            "tmp/nobrain-camera-rotation");
        rotationFile.getParentFile().mkdirs();
        try (FileWriter writer = new FileWriter(rotationFile, false)) {
            writer.write(flipMethod);
            writer.write('\n');
            diagnostic("camera orientation sensor=" + sensorDegrees
                + " display=" + displayDegrees + " front=" + front
                + " flip=" + flipMethod);
        } catch (Exception error) {
            diagnostic("camera orientation publish failed: " + error);
        }
    }

    /** Rotate planar I420 without relying on optional guest GStreamer plugins. */
    private static byte[] rotateI420(byte[] source, int width, int height, int degrees) {
        if (degrees != 90 && degrees != 180 && degrees != 270) return source;
        byte[] output = new byte[source.length];
        int ySize = width * height;
        int chromaWidth = width / 2;
        int chromaHeight = height / 2;
        int chromaSize = chromaWidth * chromaHeight;
        rotatePlane(source, 0, output, 0, width, height, degrees);
        rotatePlane(source, ySize, output, ySize,
            chromaWidth, chromaHeight, degrees);
        rotatePlane(source, ySize + chromaSize, output, ySize + chromaSize,
            chromaWidth, chromaHeight, degrees);
        return output;
    }

    private static void rotatePlane(byte[] source, int sourceOffset,
            byte[] output, int outputOffset, int width, int height, int degrees) {
        if (degrees == 180) {
            int planeSize = width * height;
            for (int index = 0; index < planeSize; index++) {
                output[outputOffset + planeSize - 1 - index] = source[sourceOffset + index];
            }
            return;
        }
        int outputWidth = height;
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                int outputX;
                int outputY;
                if (degrees == 90) {
                    outputX = height - 1 - y;
                    outputY = x;
                } else {
                    outputX = y;
                    outputY = width - 1 - x;
                }
                output[outputOffset + outputY * outputWidth + outputX] =
                    source[sourceOffset + y * width + x];
            }
        }
    }

    private void createCameraSession(CameraDevice camera) {
        try {
            camera.createCaptureSession(Collections.singletonList(imageReader.getSurface()),
                new CameraCaptureSession.StateCallback() {
                    @Override public void onConfigured(CameraCaptureSession session) {
                        if (!running) { session.close(); return; }
                        cameraSession = session;
                        try {
                            CaptureRequest.Builder request = camera.createCaptureRequest(
                                CameraDevice.TEMPLATE_RECORD);
                            request.addTarget(imageReader.getSurface());
                            request.set(CaptureRequest.CONTROL_AF_MODE,
                                CaptureRequest.CONTROL_AF_MODE_CONTINUOUS_VIDEO);
                            if (cameraFpsRange != null) {
                                request.set(CaptureRequest.CONTROL_AE_TARGET_FPS_RANGE,
                                    cameraFpsRange);
                            }
                            session.setRepeatingRequest(request.build(), null, cameraHandler);
                            Log.i(TAG, "Android camera capture started");
                            diagnostic("Android camera capture started");
                        } catch (Exception error) {
                            Log.e(TAG, "camera repeating request failed: " + error.getMessage());
                            diagnostic("camera repeating request failed: " + error);
                        }
                    }
                    @Override public void onConfigureFailed(CameraCaptureSession session) {
                        Log.e(TAG, "camera session configuration failed");
                        diagnostic("camera session configuration failed");
                    }
                }, cameraHandler);
        } catch (CameraAccessException error) {
            Log.e(TAG, "camera session creation failed: " + error.getMessage());
            diagnostic("camera session creation failed: " + error);
        }
    }

    private void runCameraWriter() {
        byte[] blankFrame = new byte[CAMERA_WIDTH * CAMERA_HEIGHT * 3 / 2];
        java.util.Arrays.fill(blankFrame, 0, CAMERA_WIDTH * CAMERA_HEIGHT, (byte) 16);
        java.util.Arrays.fill(blankFrame, CAMERA_WIDTH * CAMERA_HEIGHT,
            blankFrame.length, (byte) 128);
        while (running) {
            Socket socket = null;
            OutputStream output = null;
            try {
                socket = new Socket();
                socket.connect(new InetSocketAddress("127.0.0.1", 4715), 2000);
                socket.setTcpNoDelay(true);
                output = socket.getOutputStream();
                Log.i(TAG, "Android camera connected to Linux raw I420 video bridge");
                diagnostic("camera connected to Linux raw I420 bridge port 4715");
                while (running) {
                    // Camera2 delivery and the fixed-rate TCP writer are not
                    // phase-locked. Reuse the newest valid frame when Camera2
                    // is a few milliseconds late instead of inserting a black
                    // frame, which appears as flicker in Chromium/WebRTC.
                    byte[] frame = latestFrame.get();
                    output.write(frame != null ? frame : blankFrame);
                    try { Thread.sleep(1000 / CAMERA_FPS); }
                    catch (InterruptedException ignored) {}
                }
            } catch (Exception error) {
                if (running) {
                    Log.w(TAG, "camera bridge reconnecting: " + error.getMessage());
                    diagnostic("camera writer reconnect: " + error);
                }
            } finally {
                try { if (output != null) output.close(); } catch (Exception ignored) {}
                try { if (socket != null) socket.close(); } catch (Exception ignored) {}
            }
            sleepRetry();
        }
    }

    private synchronized void diagnostic(String message) {
        try {
            File parent = diagnosticFile.getParentFile();
            if (parent != null && !parent.exists()) parent.mkdirs();
            try (FileWriter writer = new FileWriter(diagnosticFile, true)) {
                writer.write(System.currentTimeMillis() + " " + message + "\n");
            }
        } catch (Exception ignored) {
            Log.w(TAG, "cannot write media diagnostic: " + ignored.getMessage());
        }
    }

    private static byte[] toI420(Image image) {
        Rect crop = image.getCropRect();
        int width = crop.width();
        int height = crop.height();
        byte[] output = new byte[width * height * 3 / 2];
        int offset = 0;
        Image.Plane[] planes = image.getPlanes();
        for (int planeIndex = 0; planeIndex < 3; planeIndex++) {
            Image.Plane plane = planes[planeIndex];
            ByteBuffer buffer = plane.getBuffer();
            int shift = planeIndex == 0 ? 0 : 1;
            int planeWidth = width >> shift;
            int planeHeight = height >> shift;
            int cropLeft = crop.left >> shift;
            int cropTop = crop.top >> shift;
            int rowStride = plane.getRowStride();
            int pixelStride = plane.getPixelStride();
            int base = buffer.position() + cropTop * rowStride + cropLeft * pixelStride;
            for (int row = 0; row < planeHeight; row++) {
                int rowBase = base + row * rowStride;
                for (int column = 0; column < planeWidth; column++)
                    output[offset++] = buffer.get(rowBase + column * pixelStride);
            }
        }
        return output;
    }

    private static void sleepRetry() {
        try { Thread.sleep(1000); } catch (InterruptedException ignored) {}
    }

    private static Range<Integer> chooseCameraFpsRange(Range<Integer>[] ranges) {
        if (ranges == null || ranges.length == 0) return null;
        Range<Integer> best = ranges[0];
        int bestScore = Integer.MAX_VALUE;
        for (Range<Integer> range : ranges) {
            int distance = CAMERA_FPS < range.getLower()
                ? range.getLower() - CAMERA_FPS
                : CAMERA_FPS > range.getUpper() ? CAMERA_FPS - range.getUpper() : 0;
            int score = distance * 1000 + range.getUpper() - range.getLower();
            if (score < bestScore) {
                best = range;
                bestScore = score;
            }
        }
        return best;
    }
}
