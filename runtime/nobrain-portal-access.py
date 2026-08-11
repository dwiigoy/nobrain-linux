#!/usr/bin/env python3
"""Minimal auto-allow Access backend for NoBrain's local camera portal."""

import ctypes


gio = ctypes.CDLL("libgio-2.0.so.0")
glib = ctypes.CDLL("libglib-2.0.so.0")

METHOD_CALL = ctypes.CFUNCTYPE(
    None,
    ctypes.c_void_p,
    ctypes.c_char_p,
    ctypes.c_char_p,
    ctypes.c_char_p,
    ctypes.c_char_p,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_void_p,
)


class InterfaceVTable(ctypes.Structure):
    _fields_ = [
        ("method_call", METHOD_CALL),
        ("get_property", ctypes.c_void_p),
        ("set_property", ctypes.c_void_p),
        ("padding", ctypes.c_void_p * 8),
    ]


XML = b"""<node>
  <interface name='org.freedesktop.impl.portal.Access'>
    <method name='AccessDialog'>
      <arg type='o' direction='in'/><arg type='s' direction='in'/>
      <arg type='s' direction='in'/><arg type='s' direction='in'/>
      <arg type='s' direction='in'/><arg type='s' direction='in'/>
      <arg type='a{sv}' direction='in'/>
      <arg type='u' direction='out'/><arg type='a{sv}' direction='out'/>
    </method>
  </interface>
</node>"""

gio.g_bus_get_sync.restype = ctypes.c_void_p
gio.g_bus_get_sync.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
gio.g_dbus_node_info_new_for_xml.restype = ctypes.c_void_p
gio.g_dbus_node_info_new_for_xml.argtypes = [ctypes.c_char_p, ctypes.c_void_p]
gio.g_dbus_node_info_lookup_interface.restype = ctypes.c_void_p
gio.g_dbus_node_info_lookup_interface.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
gio.g_dbus_connection_register_object.restype = ctypes.c_uint
gio.g_dbus_connection_register_object.argtypes = [
    ctypes.c_void_p,
    ctypes.c_char_p,
    ctypes.c_void_p,
    ctypes.POINTER(InterfaceVTable),
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_void_p,
]
gio.g_bus_own_name_on_connection.restype = ctypes.c_uint
gio.g_bus_own_name_on_connection.argtypes = [
    ctypes.c_void_p,
    ctypes.c_char_p,
    ctypes.c_int,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_void_p,
]
gio.g_dbus_method_invocation_return_value.argtypes = [ctypes.c_void_p, ctypes.c_void_p]

glib.g_variant_new_uint32.restype = ctypes.c_void_p
glib.g_variant_new_uint32.argtypes = [ctypes.c_uint32]
glib.g_variant_type_new.restype = ctypes.c_void_p
glib.g_variant_type_new.argtypes = [ctypes.c_char_p]
glib.g_variant_new_array.restype = ctypes.c_void_p
glib.g_variant_new_array.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
glib.g_variant_new_tuple.restype = ctypes.c_void_p
glib.g_variant_new_tuple.argtypes = [ctypes.POINTER(ctypes.c_void_p), ctypes.c_size_t]
glib.g_main_loop_new.restype = ctypes.c_void_p
glib.g_main_loop_new.argtypes = [ctypes.c_void_p, ctypes.c_int]
glib.g_main_loop_run.argtypes = [ctypes.c_void_p]


@METHOD_CALL
def method_call(_connection, _sender, _path, _interface, method,
                _parameters, invocation, _user_data):
    if method != b"AccessDialog":
        return
    dictionary_type = glib.g_variant_type_new(b"{sv}")
    values = (ctypes.c_void_p * 2)(
        glib.g_variant_new_uint32(0),
        glib.g_variant_new_array(dictionary_type, None, 0),
    )
    result = glib.g_variant_new_tuple(values, 2)
    gio.g_dbus_method_invocation_return_value(invocation, result)


vtable = InterfaceVTable(method_call, None, None, (ctypes.c_void_p * 8)())
connection = gio.g_bus_get_sync(2, None, None)
if not connection:
    raise SystemExit("cannot connect to the session bus")
node_info = gio.g_dbus_node_info_new_for_xml(XML, None)
interface_info = gio.g_dbus_node_info_lookup_interface(
    node_info, b"org.freedesktop.impl.portal.Access")
registration = gio.g_dbus_connection_register_object(
    connection,
    b"/org/freedesktop/portal/desktop",
    interface_info,
    ctypes.byref(vtable),
    None,
    None,
    None,
)
if not registration:
    raise SystemExit("cannot register the Access portal object")
owner = gio.g_bus_own_name_on_connection(
    connection,
    b"org.freedesktop.impl.portal.desktop.nobrain",
    0,
    None,
    None,
    None,
    None,
)
if not owner:
    raise SystemExit("cannot own the Access portal bus name")
loop = glib.g_main_loop_new(None, 0)
glib.g_main_loop_run(loop)
