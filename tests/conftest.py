"""Windows compatibility helpers for genlayer-test direct mode."""

import os
import sys
import tempfile


def pytest_configure(config):
    if sys.platform != "win32":
        return

    try:
        import gltest.direct.loader as loader
    except Exception:
        return

    def inject_message_to_fd0_windows(vm):
        from genlayer.py import calldata
        from genlayer.py.types import Address

        sender_addr = Address(vm.sender) if isinstance(vm.sender, bytes) else vm.sender
        contract_addr = (
            Address(vm._contract_address)
            if isinstance(vm._contract_address, bytes)
            else vm._contract_address
        )
        origin_addr = Address(vm.origin) if isinstance(vm.origin, bytes) else vm.origin

        message_data = {
            "contract_address": contract_addr,
            "sender_address": sender_addr,
            "origin_address": origin_addr,
            "stack": [],
            "value": vm._value,
            "datetime": vm._datetime,
            "is_init": False,
            "chain_id": vm._chain_id,
            "entry_kind": 0,
            "entry_data": b"",
            "entry_stage_data": None,
        }

        encoded = calldata.encode(message_data)
        temp = tempfile.NamedTemporaryFile(delete=False)
        vm._windows_stdin_temp_path = temp.name
        try:
            temp.write(encoded)
            temp.flush()
            temp.seek(0)
            original_stdin = os.dup(0)
            vm._original_stdin_fd = original_stdin
            os.dup2(temp.fileno(), 0)
        finally:
            temp.close()

    loader._inject_message_to_fd0 = inject_message_to_fd0_windows
