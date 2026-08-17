import torch


def get_device():
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


def get_device_name():
    if torch.cuda.is_available():
        return torch.cuda.get_device_name(0)
    return "CPU"


def get_available_devices():
    devices = [("CPU", "cpu")]
    if torch.cuda.is_available():
        devices.append((f"CUDA ({torch.cuda.get_device_name(0)})", "cuda"))
    return devices


def is_cuda_available():
    return torch.cuda.is_available()
