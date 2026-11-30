import numpy as np

x = np.array([3, 2])
y = np.array([5, 1])

print(f"Vector x: {x}")
print(f"Vector y: {y}\n")

print(f"Cộng (x + y): {x + y}")

print(f"Trừ (x - y): {x - y}")

print(f"Nhân từng phần tử (x * y): {x * y}")
print(f"Tích vô hướng (x @ y): {np.dot(x,y)}\n")  # Hoặc np.dot(x, y)

x_2d = np.array([[3, 2]])
print(f"Vector 2D ban đầu (hàng):\n{x_2d}")
print(f"Chuyển vị của nó (cột):\n{x_2d.T}")
