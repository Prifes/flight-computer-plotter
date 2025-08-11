def altitude_from_pressure(p, t):
    """
    Calculate altitude from pressure and temperature.

    Parameters:
        P : float
            Measured pressure in Pascals
        T : float
            Measured temperature in Celsius

    Returns:
        float : altitude in meters
    """

    # Constants
    P0 = 101325.0          # Sea level standard pressure (Pa)
    L = 0.0065             # Temperature lapse rate (K/m)
    R = 287.05              # Gas constant for dry air (J/(kg·K))
    g = 9.80665             # Gravity (m/s²)

    # Convert temperature to Kelvin
    t_k = t + 273.15

    # Formula
    altitude = (t_k / L) * ((P0 / p) ** (R * L / g) - 1)
    return altitude