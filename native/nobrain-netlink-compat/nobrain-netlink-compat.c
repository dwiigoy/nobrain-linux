// SPDX-License-Identifier: GPL-3.0-only
#define _GNU_SOURCE

#include <dlfcn.h>
#include <linux/netlink.h>
#include <linux/rtnetlink.h>
#include <net/if.h>
#include <stdint.h>
#include <string.h>
#include <stddef.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <unistd.h>

#ifndef IFF_LOWER_UP
#define IFF_LOWER_UP 0x10000
#endif

static int pending_link_fd = -1;
static uint32_t pending_link_sequence;

/*
 * Android's app sandbox permits unicast NETLINK_ROUTE queries but rejects
 * binding a Linux desktop process's route socket. Unbound NETLINK_ROUTE
 * sockets can still issue the unicast RTM_GETADDR/RTM_GETLINK dumps used by
 * Chromium. Chromium otherwise treats the bind failure as an empty interface
 * list, which leaves WebRTC without ICE candidates. Pretend this one bind
 * succeeded; the first sendto() auto-binds the socket for unicast replies.
 */
int bind(int fd, const struct sockaddr *address, socklen_t address_length) {
    static int (*real_bind)(int, const struct sockaddr *, socklen_t);
    if (!real_bind) {
        real_bind = (int (*)(int, const struct sockaddr *, socklen_t))
            dlsym(RTLD_NEXT, "bind");
    }

    if (real_bind && address && address->sa_family == AF_NETLINK
            && address_length >= sizeof(struct sockaddr_nl)) {
        return 0;
    }
    return real_bind(fd, address, address_length);
}

ssize_t sendto(int fd, const void *buffer, size_t length, int flags,
               const struct sockaddr *destination,
               socklen_t destination_length) {
    static ssize_t (*real_sendto)(int, const void *, size_t, int,
                                  const struct sockaddr *, socklen_t);
    if (!real_sendto) {
        real_sendto = (ssize_t (*)(int, const void *, size_t, int,
                                   const struct sockaddr *, socklen_t))
            dlsym(RTLD_NEXT, "sendto");
    }

    if (buffer && length >= sizeof(struct nlmsghdr)) {
        const struct nlmsghdr *header = (const struct nlmsghdr *)buffer;
        if (header->nlmsg_type == RTM_GETLINK) {
            pending_link_fd = fd;
            pending_link_sequence = header->nlmsg_seq;
            return (ssize_t)length;
        }
    }
    return real_sendto(fd, buffer, length, flags, destination,
                       destination_length);
}

ssize_t recv(int fd, void *buffer, size_t length, int flags) {
    static ssize_t (*real_recv)(int, void *, size_t, int);
    if (!real_recv) {
        real_recv = (ssize_t (*)(int, void *, size_t, int))
            dlsym(RTLD_NEXT, "recv");
    }

    if (fd != pending_link_fd) {
        return real_recv(fd, buffer, length, flags);
    }
    pending_link_fd = -1;

    unsigned char *output = (unsigned char *)buffer;
    size_t used = 0;
    int control = socket(AF_INET, SOCK_DGRAM, 0);
    if (control >= 0) {
        for (int index = 1; index <= 64; ++index) {
            struct ifreq request;
            memset(&request, 0, sizeof(request));
            request.ifr_ifindex = index;
            if (ioctl(control, SIOCGIFNAME, &request) != 0) {
                continue;
            }
            if (ioctl(control, SIOCGIFFLAGS, &request) != 0) {
                continue;
            }

            size_t message_length = NLMSG_SPACE(sizeof(struct ifinfomsg));
            if (used + message_length > length) {
                break;
            }
            struct nlmsghdr *header = (struct nlmsghdr *)(output + used);
            memset(header, 0, message_length);
            header->nlmsg_len = NLMSG_LENGTH(sizeof(struct ifinfomsg));
            header->nlmsg_type = RTM_NEWLINK;
            header->nlmsg_flags = NLM_F_MULTI;
            header->nlmsg_seq = pending_link_sequence;

            struct ifinfomsg *link = (struct ifinfomsg *)NLMSG_DATA(header);
            link->ifi_family = AF_UNSPEC;
            link->ifi_index = index;
            link->ifi_flags = request.ifr_flags;
            /*
             * SIOCGIFFLAGS exposes the historical 16-bit flag set, so it
             * cannot report IFF_LOWER_UP (0x10000). Chromium requires that
             * carrier flag before treating an interface as online. Android's
             * wlan interface reports both IFF_UP and IFF_RUNNING here; use
             * that pair as the compatible carrier signal for non-loopback
             * interfaces.
             */
            if ((link->ifi_flags & IFF_UP)
                    && (link->ifi_flags & IFF_RUNNING)
                    && !(link->ifi_flags & IFF_LOOPBACK)) {
                link->ifi_flags |= IFF_LOWER_UP;
            }
            link->ifi_change = UINT32_MAX;
            used += message_length;
        }
        close(control);
    }

    size_t done_length = NLMSG_SPACE(0);
    if (used + done_length <= length) {
        struct nlmsghdr *done = (struct nlmsghdr *)(output + used);
        memset(done, 0, done_length);
        done->nlmsg_len = NLMSG_LENGTH(0);
        done->nlmsg_type = NLMSG_DONE;
        done->nlmsg_seq = pending_link_sequence;
        used += done_length;
    }
    return (ssize_t)used;
}
