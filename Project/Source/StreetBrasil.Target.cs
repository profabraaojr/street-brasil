using UnrealBuildTool;

public class StreetBrasilTarget : TargetRules
{
	public StreetBrasilTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("StreetBrasil");
	}
}
