using UnrealBuildTool;

public class StreetBrasilEditorTarget : TargetRules
{
	public StreetBrasilEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("StreetBrasil");
	}
}
