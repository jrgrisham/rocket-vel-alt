#!/usr/bin/env python

"""
This script loads the 1976 ISA and generates a grid of pressure, temperature,
velocity points to be evaluated.
"""

import os
from dataclasses import dataclass
#import shutil
import subprocess
import pathlib
import numpy as np
import pandas as pd
#import matplotlib.pyplot as plt

@dataclass
class State:
    pressure: float
    velocity: float
    temperature: float


def post_shock_state(state_pre: State, method: int=1) -> State:
    """Computes post-shock equilibrium state using Mutation++.

    Args:
        state_pre (State): pre-shock state
        method (int): solution algorithm (0 => Bisection, 1 => Newton-Raphson)

    Returns:
        State: post-shock state
    """

    #exe_path = shutil.which("mppshock_velalt")
    #if exe_path is None:
    #    raise FileNotFoundError("Unable to find executable named mppshock_velalt.")
    exe_path = "mppshock_velalt"

    command = f"{exe_path} " + \
            f"-P {state_pre.pressure} " + \
            f"-T {state_pre.temperature} " + \
            f"-V {state_pre.velocity} " + \
            f"-m {method}"

    try:

        # Run command and capture output
        env = os.environ.copy()
        #env["LC_RPATH"] = "/Users/jgrisham/repos/git/mutationpp/install/lib"
        #process = subprocess.Popen(
        #        [command],
        #        env=env,
        #        stdout=subprocess.PIPE,
        #        stderr=subprocess.PIPE,
        #        text=True,
        #        shell=True,
        #        bufsize=1,  # Line buffered
        #        universal_newlines=True,
        #        executable="/bin/zsh"
        #        )
        #stdout, stderr = process.communicate(timeout=5)
        #result = subprocess.run(
        #    command, capture_output=True, text=True, check=True, shell=True
        #)
        print(f"[INFO] {stdout}")

        # Print stderr if it exists.
        if stderr:
            print(f"[STDERR]: {stderr}")

        # Process output.
        data = list(map(float, stdout.strip().split(",")))
        return State(*data)

    #except subprocess.CalledProcessError as e:
    #    print(f"[ERROR] Command failed with error: {e}")
    #    raise
    #except FileNotFoundError:
    #    print("[ERROR] Command not found.")
    #    raise
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        raise

# Set inputs.
vel = np.linspace(500.0, 11_000.0, 200)
alt = np.linspace(0.0, 90_000.0, 200)

# Load data.
script_dir = pathlib.Path(__file__).resolve().parent
data_dir = script_dir / "data"
isa_file = data_dir / "isa_1976.csv"
isa = pd.read_csv(isa_file)

# Create velocity-altitude grid.
vel_array, alt_array = np.meshgrid(vel, alt)
vel = vel_array.flatten()
alt = alt_array.flatten()

# Interpolate for freestream conditions at each altitude.
pressure = np.interp(alt, isa["Altitude [m]"], isa["Pressure [pascal]"])
temperature = np.interp(alt, isa["Altitude [m]"], isa["Temperature [Kelvin]"])

# Write data to file.
#output_path = data_dir / "vel_alt_conditions"
#with open(output_path, "w", encoding="utf-8") as output_file:
#    output_file.write(f"{len(pressure):d}\n")
#    for veli, alti, pressi, tempi in zip(vel, alt, pressure, temperature):
#        output_file.write(f"{veli:.6e} {alti:.6e} {pressi:.6e} {tempi:.6e}\n")

print(post_shock_state(State(pressure[0], vel[0], temperature[0])))
