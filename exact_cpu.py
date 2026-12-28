"""Use the upstream SciPy KD tree for exact KNN, including high dimensions.
FAISS is unavailable here. Never substitute for approximate searches."""
import sys, types
from anchormap import _cpu_setup as setup
def use_tree():
    try:
        import faiss
    except ImportError:
        sys.modules['faiss'] = types.SimpleNamespace(omp_set_num_threads=lambda threads:None)
    setup.KD_MAX_DIM=10000
