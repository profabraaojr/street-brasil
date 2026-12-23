using UnrealBuildTool;

public class StreetBrasil : ModuleRules
{
	public StreetBrasil(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine" });
		// Adicionar EnhancedInput, ChaosVehicles, Niagara e UMG quando houver codigo que os use.
	}
}
