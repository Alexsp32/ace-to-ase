import marimo

__generated_with = "0.20.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import ase.io
    from ase.calculators.socketio import SocketIOCalculator, SocketServer
    import subprocess

    return SocketIOCalculator, ase, mo, subprocess


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Testing socket connection between ACEpotentials.jl and ase

    ## Install instructions
    Make sure that a Julia version is available, then run `julia initialise.jl`.

    This will initialise a Julia project with everything you need to run the socket driver. Take note of which path you ran this script in, since you will need to use it later.

    Since the socket calculator needs to know what the structures we're evaluating the potential for look like, we will save a structure protoype first.
    """)
    return


@app.cell
def _(ase, mo):
    structures_to_evaluate = ase.io.read(
        "{}/fromscratch_mace_validation_allfacets.xyz".format(mo.notebook_dir()),
        index = ":"
    )
    ase.io.write(
        "{}/prototype_structure.xyz".format(mo.notebook_dir()), 
        structures_to_evaluate[0]
    )
    return (structures_to_evaluate,)


@app.cell
def _(SocketIOCalculator):
    ace_calculator = SocketIOCalculator(
        port = 12350, # Arbitrary choice
        timeout = 120 # Terminate if ACE hasn't loaded quickly enough
    )
    return (ace_calculator,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    To use the socket calculator, we need to activate the Julia potential driver. To ensure the background Julia process doesn't run indefinitely, we need to close it after we're finished using the calculator.

    In the example below, this is done in a `with` block.
    You can launch the Julia process without the `with` block, just make sure to send a `ace_calculator.close()` at the end to let the potential driver know it can quit.
    """)
    return


@app.cell
def _(ace_calculator, mo, structures_to_evaluate, subprocess):
    potential_energies = []
    forces = []
    with subprocess.Popen(
        [
            "/software/easybuild/software/Julia/1.12.4/bin/julia",
            "--project={}".format(mo.notebook_dir()), # Put the path to the folder that Project.toml was created in, but not Project.toml itself. 
            "serve-iPi-socket.jl", # Path to the serve-iPi-socket.jl script file. 
            "-s",
            "{}/prototype_structure.xyz".format(mo.notebook_dir()),
            "-p", # Which port to use, needs to be identical to the SocketIOCalculator
            "12350",
            "-m", # ACEpotentials model file location
            "{}/model01/ace_model.json".format(mo.notebook_dir()),
        ],
        env= {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"},
    ) as jl_process:
        for atoms in mo.status.progress_bar(structures_to_evaluate):
            potential_energies.append(ace_calculator.get_potential_energy(atoms))
            forces.append(ace_calculator.get_forces(atoms))
        ace_calculator.close()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Right now, the speed is pretty awful, but I hope this is mainly down to me running it in a notebook process.
    """)
    return


@app.cell
def _():
    import shlex
    shlex.split("julia --project=. serve-iPi-socket.jl -s prototype_structure.xyz  -p 12347 -m model01/ace_model.json")
    return


if __name__ == "__main__":
    app.run()
