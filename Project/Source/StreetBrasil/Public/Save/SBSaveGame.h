#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "SBSaveGame.generated.h"

/** Progresso salvo localmente. */
UCLASS()
class STREETBRASIL_API USBSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	/** Carrega o slot padrao; devolve um save novo se nao existir. */
	static USBSaveGame* LoadOrCreate();

	/** Grava no slot padrao. Devolve false se a gravacao falhar. */
	bool Write();

	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Progresso")
	int32 CompletedLaps = 0;

	/** Estagio de evolucao por veiculo (0 = original de fabrica). */
	UPROPERTY(SaveGame, BlueprintReadWrite, Category = "Progresso")
	TMap<FName, int32> VehicleStages;
};
