import numpy as np

print("1) Умножение матриц А(3х5) на В(5х2):")
A = np.random.randint(1, 10, (3, 5))
B = np.random.randint(1, 10, (5, 2))
print(A @ B) # Оператор матричного умножения

print("\n2) Умножение матрицы (5х3) на трехмерный вектор:")
M_5x3 = np.random.randint(1, 10, (5, 3))
vec_3 = np.array([1, 2, 3])
print(M_5x3 @ vec_3)

print("\n3) Решение СЛАУ (3x3):")
K = np.array([[2, 1, 1], [1, -1, 0], [3, -1, 2]], dtype=float)
V = np.array([2, -2, 2], dtype=float)
print(np.linalg.solve(K, V))

print("\n4) Расчет определителя:")
M_det = np.array([[4, 7], [2, 6]], dtype=float)
print(np.linalg.det(M_det))

print("\n5) Обратная и транспонированная матрицы:")
M = np.array([[1, 2], [3, 4]], dtype=float)
print("Транспонированная:\n", M.T)
print("Обратная:\n", np.linalg.inv(M))

print("\n--- Проверка свойства определителя на матрице 5х5 ---")
M_5x5 = np.random.uniform(1.0, 5.0, (5, 5))
det_direct = np.linalg.det(M_5x5)
eigenvalues = np.linalg.eigvals(M_5x5)
det_via_eigen = np.prod(eigenvalues)

print(f"Прямой определитель: {det_direct:.6f}")
print(f"Через собственные значения: {det_via_eigen.real:.6f}")
print(f"Результаты совпадают? -> {np.isclose(det_direct, det_via_eigen.real)}")
