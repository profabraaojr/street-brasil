#pragma once

#include "CoreMinimal.h"

STREETBRASIL_API DECLARE_LOG_CATEGORY_EXTERN(LogStreetBrasil, Log, All);

/** Falha recuperavel: registra e sai da funcao. Use check() apenas para invariantes. */
#define SB_ENSURE_OR_RETURN(Condition, ...)                                        \
	if (!ensure(Condition))                                                        \
	{                                                                              \
		UE_LOG(LogStreetBrasil, Error, TEXT("Condicao falhou: %s"), TEXT(#Condition)); \
		return __VA_ARGS__;                                                        \
	}
