import Pkg
Pkg.activate(".")
Pkg.add(
	[
		Pkg.PackageSpec(url = "https://github.com/acesuit/ACEpotentials.jl.git",),
		Pkg.PackageSpec(name = "IPICalculator"),
		Pkg.PackageSpec(name = "AtomsBase"),
		Pkg.PackageSpec(name = "AtomsCalculators"),
		Pkg.PackageSpec(name = "Unitful"),
		Pkg.PackageSpec(name = "UnitfulAtomic"),
		Pkg.PackageSpec(name = "ArgParse"),
		Pkg.PackageSpec(name = "ExtXYZ"),
	]
)
Pkg.instantiate()
Pkg.precompile()
printstyled("Julia installation complete", bold=true)