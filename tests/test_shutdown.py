"""ShutdownGuard holds logind's delay lock and runs its callback before
releasing it, so the OBEX sessions close before Bluetooth stops."""
import os

import dbus.exceptions

from iphonebridge import shutdown


class Fd:
    def __init__(self, fd):
        self.fd = fd

    def take(self):
        return self.fd


class Manager:
    def __init__(self, fail=False):
        self.calls, self.fail = [], fail

    def Inhibit(self, what, who, why, mode, dbus_interface=None):
        self.calls.append((what, who, mode))
        if self.fail:
            raise dbus.exceptions.DBusException("denied")
        r, w = os.pipe()
        os.close(w)
        return Fd(r)

    def get_dbus_method(self, member, dbus_interface=None):
        return getattr(self, member)


class Match:
    def __init__(self):
        self.removed = False

    def remove(self):
        self.removed = True


class Bus:
    def __init__(self, fail=False):
        self.manager = Manager(fail)
        self.handler = None
        self.match = Match()

    def add_signal_receiver(self, handler, signal_name=None, dbus_interface=None,
                            bus_name=None, path=None):
        assert (signal_name, dbus_interface, bus_name, path) == (
            "PrepareForShutdown", shutdown.LOGIN1_MANAGER, shutdown.LOGIN1,
            shutdown.LOGIN1_PATH)
        self.handler = handler
        return self.match

    def get_object(self, name, path):
        assert (name, path) == (shutdown.LOGIN1, shutdown.LOGIN1_PATH)
        return self.manager


def fd_open(fd):
    try:
        os.fstat(fd)
    except OSError:
        return False
    return True


def test_takes_a_delay_lock_on_shutdown():
    bus = Bus()
    guard = shutdown.ShutdownGuard(lambda: None, bus=bus)
    guard.start()
    assert bus.manager.calls == [("shutdown", "iphonebridge", "delay")]
    assert guard._fd is not None and fd_open(guard._fd)


def test_runs_the_callback_while_the_lock_is_held_then_releases_it():
    bus = Bus()
    seen = []
    guard = shutdown.ShutdownGuard(lambda: seen.append(fd_open(fd)), bus=bus)
    guard.start()
    fd = guard._fd
    bus.handler(True)
    assert seen == [True]
    assert guard._fd is None and not fd_open(fd)


def test_releases_the_lock_when_the_callback_fails():
    bus = Bus()

    def boom():
        raise RuntimeError("boom")

    guard = shutdown.ShutdownGuard(boom, bus=bus)
    guard.start()
    fd = guard._fd
    bus.handler(True)
    assert guard._fd is None and not fd_open(fd)


def test_a_cancelled_shutdown_runs_nothing():
    bus = Bus()
    seen = []
    guard = shutdown.ShutdownGuard(lambda: seen.append(1), bus=bus)
    guard.start()
    bus.handler(False)
    assert seen == []
    assert guard._fd is not None


def test_runs_without_a_lock_when_logind_refuses():
    bus = Bus(fail=True)
    seen = []
    guard = shutdown.ShutdownGuard(lambda: seen.append(1), bus=bus)
    guard.start()
    assert guard._fd is None
    bus.handler(True)
    assert seen == [1]


def test_stop_removes_the_match_and_releases_the_lock():
    bus = Bus()
    guard = shutdown.ShutdownGuard(lambda: None, bus=bus)
    guard.start()
    fd = guard._fd
    guard.stop()
    assert bus.match.removed
    assert guard._fd is None and not fd_open(fd)
