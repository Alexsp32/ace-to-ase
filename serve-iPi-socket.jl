using ArgParse
using IPICalculator
using AtomsCalculators
using AtomsBase
using ACEpotentials
import ExtXYZ

# Parse arguments
function argparse()
    s = ArgParseSettings()
    @add_arg_table s begin
        "--structure-prototype", "-s"
        help = "Structure prototype as an XYZ file, so the calculator knows what structure to expect."
        arg_type = String
        "--model-file", "-m"
        help = "The location of the ACEpotentials model file. "
        "--port", "-p"
        help = "The socket port to use. Default: 12346"
        default = 12346
        arg_type = Int
    end
    return parse_args(s)
end
server_params = argparse()

printstyled(
    "Loading Socket driver for ACEpotentials with the following settings:\n",
    bold = true,
)
for k in keys(server_params)
    print("$(k): ")
    printstyled("$(server_params[k])\n", color = :magenta)
end

# Loads the ACE model
ace_model, ace_meta = ACEpotentials.load_model(server_params["model-file"])

printstyled("ACE model metadata:", bold = true)
println(ace_meta)

# Loads an XYZ structure as an AtomsBase system
prototype_structure = ExtXYZ.load(server_params["structure-prototype"])

printstyled("Starting I-Pi socket driver:", bold = true)
IPICalculator.run_driver(prototype_structure, ace_model; port = server_params["port"])
