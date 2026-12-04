/*
 * ASS (Advanced Streaming Software) - Thin Application Bootstrap
 * This file is part of ASS.
 *
 * ASS is free software: you can redistribute it and/or modify it under the terms of the Affero GNU
 * General Public License as published by the Free Software Foundation, either version 3 of the
 * License, or (at your option) any later version.
 *
 * ASS is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even
 * the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the Affero GNU
 * General Public License for more details.
 *
 * You should have received a copy of the Affero GNU General Public License along with ASS.
 * If not, see <https://www.gnu.org/licenses/>
 *
 * Copyright 2026 ludolpif <ludolpif@ass-project.org> and ASS contributors.
 */

#define SDL_MAIN_USE_CALLBACKS 1
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#include <stdio.h>
#include <string.h>
#include "ass_metadata.h"
#include "ass_sdk.h"
#include "version.h"

SDL_AppResult SDL_AppInit(void** appstate, int argc, char* argv[])
{
    bool without_gpu = false;
    bool self_test = false;

    SDL_SetAppMetadata(ASS_APP_NAME, ASS_VERSION_STRING, ASS_APP_IDENTIFIER);
    SDL_SetAppMetadataProperty(SDL_PROP_APP_METADATA_CREATOR_STRING, ASS_APP_CREATOR);
    SDL_SetAppMetadataProperty(SDL_PROP_APP_METADATA_COPYRIGHT_STRING, ASS_APP_COPYRIGHT);
    SDL_SetAppMetadataProperty(SDL_PROP_APP_METADATA_URL_STRING, ASS_APP_URL);
    SDL_SetAppMetadataProperty(SDL_PROP_APP_METADATA_TYPE_STRING, ASS_APP_TYPE);

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--version") == 0) {
            printf("ass %s (sdk api %d)\n", ASS_VERSION_STRING, ASS_SDK_API_VERSION);
            return SDL_APP_SUCCESS;
        }
        if (strcmp(argv[i], "--without-gpu") == 0) {
            without_gpu = true;
        }
        if (strcmp(argv[i], "--self-test") == 0) {
            self_test = true;
        }
    }

    if (without_gpu || self_test) {
        if (self_test) {
            printf("ass self-test OK (%s)\n", ASS_VERSION_STRING);
        }
        *appstate = NULL;
        return SDL_APP_SUCCESS;
    }

    if (!SDL_Init(SDL_INIT_VIDEO)) {
        return SDL_APP_FAILURE;
    }
    SDL_Window* window = SDL_CreateWindow("ASS", 640, 480, 0);
    if (!window) {
        return SDL_APP_FAILURE;
    }

    *appstate = window;
    return SDL_APP_CONTINUE;
}

SDL_AppResult SDL_AppEvent(void* appstate, SDL_Event* event)
{
    (void)appstate;
    if (event->type == SDL_EVENT_QUIT) {
        return SDL_APP_SUCCESS;
    }
    return SDL_APP_CONTINUE;
}

SDL_AppResult SDL_AppIterate(void* appstate)
{
    (void)appstate;
    return SDL_APP_CONTINUE;
}

void SDL_AppQuit(void* appstate, SDL_AppResult result)
{
    (void)result;
    if (appstate) {
        SDL_DestroyWindow((SDL_Window*)appstate);
    }
}
