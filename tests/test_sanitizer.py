"""
Tests for AIDiagramGenerator._sanitize_script()

These tests run without any OpenAI API calls — they exercise the regex
fix-up logic that corrects common LLM mistakes in generated diagram scripts.
"""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from unittest.mock import MagicMock, patch

# Patch OpenAI so importing AIDiagramGenerator doesn't require a real key
with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
    from src.core.ai_generator import AIDiagramGenerator


@pytest.fixture
def generator():
    with patch("src.core.ai_generator.OpenAI"):
        return AIDiagramGenerator(api_key="test-key")


def sanitize(generator, script):
    return generator._sanitize_script(script)


# ---------------------------------------------------------------------------
# 1. Path import injection
# ---------------------------------------------------------------------------

class TestPathImport:
    def test_adds_pathlib_import_when_missing(self, generator):
        script = 'Path("output").mkdir(exist_ok=True)\n'
        result = sanitize(generator, script)
        assert "from pathlib import Path" in result

    def test_does_not_duplicate_pathlib_import(self, generator):
        script = 'from pathlib import Path\nPath("output").mkdir(exist_ok=True)\n'
        result = sanitize(generator, script)
        assert result.count("from pathlib import Path") == 1

    def test_no_pathlib_added_when_path_not_used(self, generator):
        script = 'from diagrams import Diagram\n'
        result = sanitize(generator, script)
        assert "from pathlib import Path" not in result


# ---------------------------------------------------------------------------
# 2. Invalid database imports (SQLite, Chroma, etc.)
# ---------------------------------------------------------------------------

class TestInvalidDatabaseImports:
    def test_removes_sqlite_from_database_import(self, generator):
        script = "from diagrams.onprem.database import PostgreSQL, SQLite\nSQLite('db')\n"
        result = sanitize(generator, script)
        assert "SQLite" not in result.split("import")[1].split("\n")[0]

    def test_replaces_sqlite_usage_with_server(self, generator):
        script = "from diagrams.onprem.database import PostgreSQL, SQLite\ndb = SQLite('db')\n"
        result = sanitize(generator, script)
        assert "Server(" in result

    def test_removes_chroma_from_import(self, generator):
        script = "from diagrams.onprem.database import PostgreSQL, Chroma\nChroma('vec')\n"
        result = sanitize(generator, script)
        assert "Chroma" not in result or "Server(" in result

    def test_removes_standalone_invalid_import_line(self, generator):
        script = "from diagrams.onprem.database import SQLite\nSQLite('db')\n"
        result = sanitize(generator, script)
        assert "from diagrams.onprem.database import SQLite" not in result


# ---------------------------------------------------------------------------
# 3. Redis / Memcached must come from onprem.inmemory
# ---------------------------------------------------------------------------

class TestRedisMemcachedImport:
    def test_redis_removed_from_database_import(self, generator):
        script = "from diagrams.onprem.database import PostgreSQL, Redis\nredis = Redis('cache')\n"
        result = sanitize(generator, script)
        assert "from diagrams.onprem.database import PostgreSQL, Redis" not in result

    def test_redis_correct_import_added(self, generator):
        script = "from diagrams.onprem.database import PostgreSQL, Redis\nredis = Redis('cache')\n"
        result = sanitize(generator, script)
        assert "from diagrams.onprem.inmemory import Redis" in result

    def test_memcached_correct_import_added(self, generator):
        script = "from diagrams.onprem.database import PostgreSQL, Memcached\ncache = Memcached('mc')\n"
        result = sanitize(generator, script)
        assert "from diagrams.onprem.inmemory import Memcached" in result

    def test_redis_already_correct_not_duplicated(self, generator):
        script = (
            "from diagrams.onprem.inmemory import Redis\n"
            "redis = Redis('cache')\n"
        )
        result = sanitize(generator, script)
        assert result.count("from diagrams.onprem.inmemory import Redis") == 1


# ---------------------------------------------------------------------------
# 4. Invalid saas submodules (payment, email, etc.)
# ---------------------------------------------------------------------------

class TestInvalidSaasModules:
    def test_removes_saas_payment_import(self, generator):
        script = "from diagrams.saas.payment import Stripe\nstripe = Stripe('pay')\n"
        result = sanitize(generator, script)
        assert "from diagrams.saas.payment" not in result

    def test_replaces_stripe_usage_with_storage(self, generator):
        script = "from diagrams.saas.payment import Stripe\nstripe = Stripe('pay')\n"
        result = sanitize(generator, script)
        assert "Storage(" in result

    def test_removes_saas_email_import(self, generator):
        script = "from diagrams.saas.email import Sendgrid\nsg = Sendgrid('email')\n"
        result = sanitize(generator, script)
        assert "from diagrams.saas.email" not in result

    def test_storage_import_added_when_needed(self, generator):
        script = "from diagrams.saas.payment import Stripe\nstripe = Stripe('pay')\n"
        result = sanitize(generator, script)
        assert "from diagrams.generic.storage import Storage" in result

    def test_storage_import_not_duplicated(self, generator):
        script = (
            "from diagrams.generic.storage import Storage\n"
            "from diagrams.saas.payment import Stripe\n"
            "stripe = Stripe('pay')\n"
        )
        result = sanitize(generator, script)
        assert result.count("from diagrams.generic.storage import Storage") == 1


# ---------------------------------------------------------------------------
# 5. LoadBalancers from generic.network -> Haproxy from onprem.network
# ---------------------------------------------------------------------------

class TestLoadBalancerFix:
    def test_removes_loadbalancers_from_generic_network(self, generator):
        script = "from diagrams.generic.network import LoadBalancers\nlb = LoadBalancers('lb')\n"
        result = sanitize(generator, script)
        assert "from diagrams.generic.network import LoadBalancers" not in result

    def test_adds_haproxy_import(self, generator):
        script = "from diagrams.generic.network import LoadBalancers\nlb = LoadBalancers('lb')\n"
        result = sanitize(generator, script)
        assert "from diagrams.onprem.network import Haproxy" in result

    def test_replaces_loadbalancers_usage_with_haproxy(self, generator):
        script = "from diagrams.generic.network import LoadBalancers\nlb = LoadBalancers('lb')\n"
        result = sanitize(generator, script)
        assert "Haproxy(" in result

    def test_valid_generic_network_nodes_preserved(self, generator):
        script = "from diagrams.generic.network import Firewall, LoadBalancers\n"
        result = sanitize(generator, script)
        assert "Firewall" in result

    def test_loadbalancer_singular_also_fixed(self, generator):
        script = "from diagrams.generic.network import LoadBalancer\nlb = LoadBalancer('lb')\n"
        result = sanitize(generator, script)
        assert "Haproxy(" in result


# ---------------------------------------------------------------------------
# 6. Server imported from wrong module
# ---------------------------------------------------------------------------

class TestServerImportFix:
    def test_server_moved_from_generic_to_onprem(self, generator):
        script = "from diagrams.generic.compute import Server\nserver = Server('s')\n"
        result = sanitize(generator, script)
        assert "from diagrams.onprem.compute import Server" in result
        assert "from diagrams.generic.compute import Server" not in result

    def test_rack_stays_in_generic_compute(self, generator):
        script = "from diagrams.generic.compute import Rack, Server\n"
        result = sanitize(generator, script)
        assert "from diagrams.generic.compute import Rack" in result
        assert "from diagrams.onprem.compute import Server" in result


# ---------------------------------------------------------------------------
# 7. Duplicate import removal
# ---------------------------------------------------------------------------

class TestDuplicateImports:
    def test_removes_duplicate_import_lines(self, generator):
        script = (
            "from diagrams import Diagram\n"
            "from diagrams import Diagram\n"
            "from diagrams.onprem.compute import Server\n"
        )
        result = sanitize(generator, script)
        assert result.count("from diagrams import Diagram") == 1

    def test_removes_empty_import_lines(self, generator):
        script = "from diagrams.onprem.database import \n"
        result = sanitize(generator, script)
        assert "from diagrams.onprem.database import \n" not in result
