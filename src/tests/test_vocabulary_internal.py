"""The model-name word list leaves out internal documents (D-20261102-02)."""
import os
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_TMP = tempfile.mkdtemp()
os.environ["INTERNAL_SOURCES_PATH"] = os.path.join(_TMP, "internal_sources.json")

import catalog  # noqa: E402
import clarify  # noqa: E402
import db  # noqa: E402
import retrieval_db as rdb  # noqa: E402


class _Col:
    def count(self):
        return 3


CHUNKS = [
    {"text": "The NV9ST board fits the NV9USB+.", "source": "NV9USB Manual.pdf", "product": "nv9usb"},
    {"text": "Service only: the ZZ123 board.", "source": "ZZ Service Note.pdf", "product": "bv30"},
    {"text": "Gateway ZZ456 port map.", "source": "icu_network_api spec.pdf", "product": "myconnect"},
    {"text": "BV20ST obsolete Dec 2025. NV9ST replaced.", "source": "Obsolete Product Notification.txt", "product": "note_val_general"},
    {"text": "Kit ZZ789 board.", "source": "Orphan Note.pdf", "product": "zz_general"},
]
CAT = {"categories": [{"key": "note_val", "products": [{"key": "note_val_general"}, {"key": "nv9usb"}, {"key": "bv30"}]}, {"key": "biometrics", "products": [{"key": "myconnect"}]}]}
for _p in (patch.object(db, "get_collection", return_value=_Col()),
           patch.object(rdb, "_get_bm25_index", return_value=(None, CHUNKS)),
           patch.object(rdb, "_drop_marked_chunks", lambda keys: None),
           patch.object(catalog, "catalog", return_value=CAT)):
    _p.start()

PRE = {"nv", "zz", "bv"}


def docs(q):
    return clarify.documented_model_products(q, set(), clarify.product_vocabulary(), PRE)


def unknown(q):
    return clarify.unknown_model_name(q, set(), clarify.product_vocabulary(), PRE)


def test_a_code_only_an_internal_document_prints_is_unknown():
    assert docs("the zz123") == ["bv30"]
    assert unknown("the zz123") is None
    rdb.set_internal(["ZZ Service Note.pdf"], True, copies=False)
    assert docs("the zz123") == []
    assert unknown("the zz123") == "ZZ123"
    assert docs("the nv9st") == ["nv9usb"]
    rdb.set_internal(["ZZ Service Note.pdf"], False, reindex=False)
    assert docs("the zz123") == ["bv30"]
    assert unknown("the zz123") is None


def test_an_excluded_sources_document_is_left_out_too():
    assert unknown("the zz456") == "ZZ456"
    assert docs("the zz456") == []


def test_a_code_only_a_shared_document_prints_is_known():
    assert unknown("the bv20st") is None
    assert clarify.product_vocabulary()["bv20st"] == {"nv9usb", "bv30"}
    assert docs("the bv20st") == []          # two products print it: names none


def test_a_code_a_product_own_page_prints_keeps_its_one_product():
    assert clarify.product_vocabulary()["nv9st"] == {"nv9usb"}
    assert docs("the nv9st") == ["nv9usb"]


def test_a_shared_document_marked_internal_is_left_out():
    rdb.set_internal(["Obsolete Product Notification.txt"], True, copies=False)
    assert unknown("the bv20st") == "BV20ST"
    rdb.set_internal(["Obsolete Product Notification.txt"], False, reindex=False)
    assert unknown("the bv20st") is None


def test_a_general_tag_with_no_catalogue_category_adds_nothing():
    assert unknown("the zz789") == "ZZ789"


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"  PASS  {name}")
    print("ALL CHECKS PASSED")
