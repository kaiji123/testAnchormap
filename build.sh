set -eu
cd upstream/anchormap/_native
omp=${LIBOMP_PREFIX:-/opt/homebrew/opt/libomp}
clang++ -O3 -std=c++17 -Xpreprocessor -fopenmp -I"$omp/include" -L"$omp/lib" -Wl,-rpath,"$omp/lib" -lomp -fno-math-errno -fno-trapping-math -fassociative-math -freciprocal-math -fno-signed-zeros -shared -fPIC anchor_native.cpp -o _lib.so
