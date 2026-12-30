import os
import unittest
from unittest.mock import patch

import torch

from genesis23.prepare import selected_device


class Genesis23DeviceTests(unittest.TestCase):
    def test_device_defaults_to_cpu(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(str(selected_device()), "cpu")

    def test_cuda_selection_is_explicit_and_validated(self):
        with patch.dict(os.environ, {"EVOMIND_DEVICE": "cuda"}, clear=True):
            if torch.cuda.is_available():
                self.assertEqual(selected_device().type, "cuda")
            else:
                with self.assertRaisesRegex(RuntimeError, "CUDA was requested"):
                    selected_device()

    def test_invalid_devices_fail_explicitly(self):
        with patch.dict(os.environ, {"EVOMIND_DEVICE": "tpu"}, clear=True):
            with self.assertRaisesRegex(ValueError, "Invalid EvoMind device"):
                selected_device()


if __name__ == "__main__":
    unittest.main()
