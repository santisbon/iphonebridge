"""Stop the daemon before the system shuts down.

At a reboot or power-off, systemd stops bluetooth.service while the user
session, and this daemon with it, is still running. The iPhone's link then
drops under obexd's open MAP, PBAP and cover-art sessions, and obexd aborts
on a D-Bus assertion ("connection != NULL" in
dbus_connection_get_object_path_data), so the user unit obex.service ends
failed on every reboot. Closing the sessions before Bluetooth stops lets
obexd shut down normally (reboots of 2026-12-10: two with the sessions open
aborted, one with them closed first did not).

logind sends PrepareForShutdown(true) when a shutdown starts, and waits
for every "delay" inhibitor lock to be released, up to its
InhibitDelayMaxSec (5 s by default), before systemd stops any unit.
ShutdownGuard holds such a lock, calls on_shutdown when the signal comes,
then releases the lock.
"""
from __future__ import annotations

import logging
import os
from collections.abc import Callable

import dbus
import dbus.exceptions

from iphonebridge.bus import system_bus

log = logging.getLogger(__name__)

LOGIN1 = "org.freedesktop.login1"
LOGIN1_PATH = "/org/freedesktop/login1"
LOGIN1_MANAGER = "org.freedesktop.login1.Manager"


class ShutdownGuard:
    """Hold a delay lock on shutdown; run on_shutdown before it proceeds."""

    def __init__(self, on_shutdown: Callable[[], None], bus=None) -> None:
        self._on_shutdown = on_shutdown
        self._bus = bus
        self._fd: int | None = None
        self._match = None

    def start(self) -> None:
        bus = self._bus or system_bus
        self._match = bus.add_signal_receiver(
            self._on_prepare,
            signal_name="PrepareForShutdown",
            dbus_interface=LOGIN1_MANAGER,
            bus_name=LOGIN1,
            path=LOGIN1_PATH,
        )
        self._take_lock(bus)

    def stop(self) -> None:
        if self._match is not None:
            try:
                self._match.remove()
            except Exception:
                pass
            self._match = None
        self._release()

    def _take_lock(self, bus) -> None:
        if self._fd is not None:
            return
        try:
            fd = dbus.Interface(
                bus.get_object(LOGIN1, LOGIN1_PATH), LOGIN1_MANAGER,
            ).Inhibit("shutdown", "iphonebridge",
                      "Close the iPhone's OBEX sessions before Bluetooth stops",
                      "delay")
        except dbus.exceptions.DBusException as e:
            log.warning("no shutdown delay lock from logind (%s): obexd may "
                        "abort at the next reboot", e.get_dbus_message())
            return
        self._fd = fd.take()

    def _release(self) -> None:
        fd, self._fd = self._fd, None
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass

    def _on_prepare(self, active) -> None:
        # False means a scheduled shutdown was cancelled. The daemon has
        # already stopped by then, so there is nothing to resume.
        if not active:
            return
        log.info("system is shutting down: closing the OBEX sessions "
                 "before Bluetooth stops")
        try:
            self._on_shutdown()
        except Exception:
            log.exception("stopping before shutdown failed")
        finally:
            self._release()
