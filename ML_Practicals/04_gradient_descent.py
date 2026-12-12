"""Use gradient descent to minimize y = (x + 3)^2."""

import matplotlib.pyplot as plt


def main():
    # Set the starting point, learning rate, and number of updates.
    x = 2.0
    learning_rate = 0.1
    iterations = 30
    x_values = [x]

    # Update x in the direction opposite to the gradient.
    for step in range(iterations):
        gradient = 2 * (x + 3)
        x -= learning_rate * gradient
        x_values.append(x)
        y = (x + 3) ** 2
        print(f"Step {step + 1:02d}: x={x:.5f}, y={y:.5f}")

    print(f"\nMinimum is near x={x:.5f}, y={(x + 3) ** 2:.5f}")

    # Plot the function and the values visited during descent.
    curve_x = [value / 10 for value in range(-60, 21)]
    curve_y = [(value + 3) ** 2 for value in curve_x]
    step_y = [(value + 3) ** 2 for value in x_values]
    plt.plot(curve_x, curve_y, label="y = (x + 3)^2")
    plt.scatter(x_values, step_y, color="red", label="Steps")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.legend()
    plt.grid(True)
    plt.show()


if __name__ == "__main__":
    main()
