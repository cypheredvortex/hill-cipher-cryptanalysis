"""Exact integer and modular matrix operations over Z/mZ without NumPy/SymPy."""
from typing import List
from hill.modular import gcd, mod_inverse

Matrix = List[List[int]]


def validate_square_matrix(matrix: Matrix) -> int:
    """Validate that matrix is a non-empty square list of lists of ints and return dimension n."""
    if not isinstance(matrix, list) or len(matrix) == 0:
        raise ValueError("Matrix must be a non-empty list of rows.")
    n = len(matrix)
    for row in matrix:
        if not isinstance(row, list) or len(row) != n:
            raise ValueError(f"Matrix must be square of dimension {n}x{n}.")
        for val in row:
            if not isinstance(val, int) or isinstance(val, bool):
                raise TypeError("Matrix entries must be integers.")
    return n


def mod_matrix(matrix: Matrix, modulus: int = 26) -> Matrix:
    """Reduce all entries of a matrix modulo modulus."""
    return [[val % modulus for val in row] for row in matrix]


def transpose(matrix: Matrix) -> Matrix:
    """Return the transpose of a matrix."""
    if not matrix or not matrix[0]:
        raise ValueError("Cannot transpose an empty matrix.")
    rows, cols = len(matrix), len(matrix[0])
    return [[matrix[r][c] for r in range(rows)] for c in range(cols)]


def minor_matrix(matrix: Matrix, row: int, column: int) -> Matrix:
    """Return the (n-1)x(n-1) submatrix obtained by removing row and column."""
    n = validate_square_matrix(matrix)
    if not (0 <= row < n and 0 <= column < n):
        raise IndexError("Row or column index out of bounds.")
    return [
        [matrix[r][c] for c in range(n) if c != column]
        for r in range(n)
        if r != row
    ]


def determinant(matrix: Matrix) -> int:
    """Compute the exact integer determinant of a square matrix via Bareiss / Laplace expansion."""
    n = validate_square_matrix(matrix)
    if n == 1:
        return matrix[0][0]
    if n == 2:
        return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    if n == 3:
        a, b, c = matrix[0]
        d, e, f = matrix[1]
        g, h, i = matrix[2]
        return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    # Exact Bareiss fraction-free elimination for n >= 4
    M = [row[:] for row in matrix]
    sign = 1
    prev_pivot = 1
    for k in range(n - 1):
        if M[k][k] == 0:
            swap_row = next((r for r in range(k + 1, n) if M[r][k] != 0), None)
            if swap_row is None:
                return 0
            M[k], M[swap_row] = M[swap_row], M[k]
            sign = -sign
        pivot = M[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * pivot - M[i][k] * M[k][j]) // prev_pivot
        prev_pivot = pivot
    return sign * M[n - 1][n - 1]


def cofactor_matrix(matrix: Matrix) -> Matrix:
    """Compute the exact integer cofactor matrix."""
    n = validate_square_matrix(matrix)
    if n == 1:
        return [[1]]
    cof = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            sign = -1 if (r + c) % 2 else 1
            cof[r][c] = sign * determinant(minor_matrix(matrix, r, c))
    return cof


def adjugate_matrix(matrix: Matrix) -> Matrix:
    """Compute the adjugate (transpose of cofactor matrix)."""
    return transpose(cofactor_matrix(matrix))


def matrix_multiply(A: Matrix, B: Matrix, modulus: int = 26) -> Matrix:
    """Multiply two compatible matrices A (r x k) and B (k x c) modulo modulus."""
    if not A or not B or not A[0] or not B[0]:
        raise ValueError("Matrices must be non-empty.")
    r_a, c_a = len(A), len(A[0])
    r_b, c_b = len(B), len(B[0])
    if c_a != r_b:
        raise ValueError(f"Incompatible dimensions for multiplication: ({r_a}x{c_a}) and ({r_b}x{c_b}).")
    result = [[0] * c_b for _ in range(r_a)]
    for i in range(r_a):
        for k in range(c_a):
            aik = A[i][k]
            if aik == 0:
                continue
            for j in range(c_b):
                result[i][j] = (result[i][j] + aik * B[k][j]) % modulus
    return result


def is_invertible_mod(matrix: Matrix, modulus: int = 26) -> bool:
    """Check whether square matrix is invertible modulo modulus: gcd(det(M), modulus) == 1."""
    det = determinant(matrix)
    return gcd(det % modulus, modulus) == 1


def matrix_mod_inverse(matrix: Matrix, modulus: int = 26) -> Matrix:
    """Compute the modular inverse of a square matrix modulo modulus using adjugate and det^-1."""
    n = validate_square_matrix(matrix)
    det = determinant(matrix)
    det_mod = det % modulus
    if gcd(det_mod, modulus) != 1:
        raise ValueError(f"Matrix is not invertible mod {modulus}: det={det}, gcd(det,{modulus})={gcd(det_mod, modulus)}.")
    det_inv = mod_inverse(det_mod, modulus)
    adj = adjugate_matrix(matrix)
    return [[(det_inv * adj[r][c]) % modulus for c in range(n)] for r in range(n)]
