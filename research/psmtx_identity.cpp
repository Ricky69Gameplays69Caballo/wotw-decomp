typedef float f32;

extern "C" void PSMTXIdentity(f32 *matrix) {
    for (unsigned i = 0; i < 12; ++i) matrix[i] = 0.0f;
    matrix[0] = 1.0f;
    matrix[5] = 1.0f;
    matrix[10] = 1.0f;
}
