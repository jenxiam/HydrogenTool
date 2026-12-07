import math

# y = 0.0137442342x^{2} + 11.7948730x - 128.727160


# Calculate power based on the demand.
def calculate_power(d):
    power = 1000 * ((-11.7948730 + math.sqrt(11.7948730 ** 2 + 0.0549769368 * (d + 128.727160))) / 0.0274884684)
    return math.trunc(power) / 1000

# Calculate the time remaining based on the demand time given per refresh.
def calculate_time_remaining(demand_time, elapsed_seconds):
    return max(0, math.ceil(float(demand_time) - elapsed_seconds))
