#include "Save/SBSaveGame.h"

#include "Core/SBLog.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	const TCHAR* SlotName = TEXT("StreetBrasil");
}

USBSaveGame* USBSaveGame::LoadOrCreate()
{
	if (UGameplayStatics::DoesSaveGameExist(SlotName, 0))
	{
		if (USBSaveGame* Loaded = Cast<USBSaveGame>(UGameplayStatics::LoadGameFromSlot(SlotName, 0)))
		{
			return Loaded;
		}
		UE_LOG(LogStreetBrasil, Warning, TEXT("Save ilegivel; criando um novo."));
	}
	return Cast<USBSaveGame>(UGameplayStatics::CreateSaveGameObject(StaticClass()));
}

bool USBSaveGame::Write()
{
	const bool bSaved = UGameplayStatics::SaveGameToSlot(this, SlotName, 0);
	if (!bSaved)
	{
		UE_LOG(LogStreetBrasil, Error, TEXT("Falha ao gravar o save."));
	}
	return bSaved;
}
