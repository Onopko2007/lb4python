import sympy as sp
import numpy as np
import matplotlib.pyplot as plt

x, y = sp.symbols('x y')
f = x**2 * sp.cos(x)

# Аналитические вычисления
der = sp.diff(f, x)
num_int = sp.integrate(f, x)

print(f"Функция: {f}")
print(f"Производная: {der}")
print(f"Интеграл: {num_int}")

# Численное решение одиночного нелинейного уравнения: x^2 - exp(-x) = 0
eq = x**2 - sp.exp(-x)
sol_eq = sp.nsolve(eq, x, 0.5)
print(f"Корень уравнения x^2 - e^-x = 0: x = {sol_eq}")

# Решение системы нелинейных уравнений: x^2 + y^2 = 4 и y = e^x
eq_sys = [x**2 + y**2 - 4, y - sp.exp(x)]
sol_sys = sp.nsolve(eq_sys, (x, y), (0, 1))
print(f"Решение нелинейной системы: x = {sol_sys[0]}, y = {sol_sys[1]}")

# Визуализация
f_num = sp.lambdify(x, f, 'numpy')
der_num = sp.lambdify(x, der, 'numpy')

x_pts = np.linspace(-5, 5, 200)
plt.figure()
plt.plot(x_pts, f_num(x_pts), label="f(x)")
plt.plot(x_pts, der_num(x_pts), label="f'(x)", linestyle="--")
plt.legend()
plt.grid(True)
plt.show()
