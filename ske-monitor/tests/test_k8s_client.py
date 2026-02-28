"""Unit tests for Kubernetes client utilities."""

import pytest
from src.core.k8s_client import parse_cpu, parse_memory, format_cpu, format_memory


class TestParseCPU:
    def test_millicores(self):
        assert parse_cpu("100m") == 100.0

    def test_cores(self):
        assert parse_cpu("1") == 1000.0
        assert parse_cpu("0.5") == 500.0

    def test_zero(self):
        assert parse_cpu("0") == 0.0
        assert parse_cpu("") == 0.0

    def test_invalid(self):
        assert parse_cpu("invalid") == 0.0


class TestParseMemory:
    def test_mebibytes(self):
        assert parse_memory("512Mi") == 512.0

    def test_gibibytes(self):
        assert parse_memory("1Gi") == 1024.0

    def test_kibibytes(self):
        result = parse_memory("1024Ki")
        assert abs(result - 1.0) < 0.01

    def test_zero(self):
        assert parse_memory("0") == 0.0
        assert parse_memory("") == 0.0


class TestFormatCPU:
    def test_millicores(self):
        assert "m" in format_cpu(500)

    def test_cores(self):
        assert "cores" in format_cpu(2000)


class TestFormatMemory:
    def test_mib(self):
        assert "MiB" in format_memory(512)

    def test_gib(self):
        assert "GiB" in format_memory(1024)
