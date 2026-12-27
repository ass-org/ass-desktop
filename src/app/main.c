/*
 * ASS (Advanced Streaming Software) - Thin Application Bootstrap (minimal demonstrator)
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
#include "ass/ass_metadata.h"
#include "ass/ass_sdk.h"
#include "version.h"

static bool test_load_mod(const char* base_dir, const char* explicit_mod_path, bool require_mod)
{
    char mod_path[1024];
    char mod_dir[1024];

    if (explicit_mod_path && explicit_mod_path[0]) {
        SDL_strlcpy(mod_path, explicit_mod_path, sizeof(mod_path));
        SDL_strlcpy(mod_dir, base_dir ? base_dir : ".", sizeof(mod_dir));
    } else {
        const char* base = (base_dir && base_dir[0]) ? base_dir : "./";
#if defined(_WIN32)
        const char* lib_name = "mod_skel_source.dll";
#elif defined(__APPLE__)
        const char* lib_name = "libmod_skel_source.dylib";
#else
        const char* lib_name = "libmod_skel_source.so";
#endif
        SDL_snprintf(mod_dir, sizeof(mod_dir), "%sdata/mods/ass-mod-skel-source", base);
        SDL_snprintf(mod_path, sizeof(mod_path), "%s/%s", mod_dir, lib_name);
    }

    if (!SDL_GetPathInfo(mod_path, NULL)) {
        if (require_mod) {
            app_error("[self-test] Required mod not found: %s", mod_path);
            return false;
        }
        app_info("[self-test] Optional mod not staged (%s); skipping mod call", mod_path);
        return true;
    }

    SDL_SharedObject* handle = SDL_LoadObject(mod_path);
    if (!handle) {
        app_error("[self-test] SDL_LoadObject failed for %s: %s", mod_path, SDL_GetError());
        return false;
    }

    ass_mod_get_version_fn ver_fn = (ass_mod_get_version_fn)SDL_LoadFunction(handle, "ass_mod_get_version");
    ass_mod_get_abi_version_fn abi_fn = (ass_mod_get_abi_version_fn)SDL_LoadFunction(handle, "ass_mod_get_abi_version");
    ass_mod_init_fn init_fn = (ass_mod_init_fn)SDL_LoadFunction(handle, "ass_mod_init");
    ass_mod_shutdown_fn shutdown_fn = (ass_mod_shutdown_fn)SDL_LoadFunction(handle, "ass_mod_shutdown");
    if (!ver_fn || !abi_fn || !init_fn || !shutdown_fn) {
        app_error("[self-test] Mod missing required entrypoints: %s", SDL_GetError());
        SDL_UnloadObject(handle);
        return false;
    }
    if (abi_fn() != ASS_SDK_ABI_VERSION) {
        app_error("[self-test] Mod ABI mismatch: got %u, expected %u", abi_fn(), ASS_SDK_ABI_VERSION);
        SDL_UnloadObject(handle);
        return false;
    }
    (void)ver_fn();

    uint32_t rc = init_fn(NULL, 0, mod_dir);
    shutdown_fn(NULL);
    SDL_UnloadObject(handle);

    if (rc != ASS_MOD_SUCCESS) {
        app_error("[self-test] ass_mod_init returned failure (%u)", rc);
        return false;
    }
    app_info("[self-test] Mod loaded and executed cleanly: %s", mod_path);
    return true;
}

SDL_AppResult SDL_AppInit(void** appstate, int argc, char* argv[])
{
    bool without_gpu = false;
    bool self_test = false;
    bool require_mod = false;
    const char* test_mod_path = NULL;

    SDL_SetAppMetadata(ASS_APP_NAME, ASS_VERSION_STRING, ASS_APP_IDENTIFIER);
    SDL_SetAppMetadataProperty(SDL_PROP_APP_METADATA_CREATOR_STRING, ASS_APP_CREATOR);
    SDL_SetAppMetadataProperty(SDL_PROP_APP_METADATA_COPYRIGHT_STRING, ASS_APP_COPYRIGHT);
    SDL_SetAppMetadataProperty(SDL_PROP_APP_METADATA_URL_STRING, ASS_APP_URL);
    SDL_SetAppMetadataProperty(SDL_PROP_APP_METADATA_TYPE_STRING, ASS_APP_TYPE);
    ass_log_set_priority(SDL_LOG_PRIORITY_INFO);

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--version") == 0) {
            printf("ass %s (sdk abi %u)\n", ASS_VERSION_STRING, ASS_SDK_ABI_VERSION);
            return SDL_APP_SUCCESS;
        }
        if (strcmp(argv[i], "--without-gpu") == 0) {
            without_gpu = true;
        }
        if (strcmp(argv[i], "--self-test") == 0) {
            self_test = true;
        }
        if (strcmp(argv[i], "--require-mod") == 0) {
            require_mod = true;
        }
        if (strcmp(argv[i], "--test-mod") == 0 && i + 1 < argc) {
            test_mod_path = argv[++i];
        }
    }

    if (without_gpu || self_test) {
        if (self_test) {
            int sdl_ver = SDL_GetVersion();
            const char* base = SDL_GetBasePath();
            app_info("%s (SDL %d.%d.%d)",
                     _("Starting ASS self-test"),
                     SDL_VERSIONNUM_MAJOR(sdl_ver),
                     SDL_VERSIONNUM_MINOR(sdl_ver),
                     SDL_VERSIONNUM_MICRO(sdl_ver));
            if (!test_load_mod(base, test_mod_path, require_mod)) {
                return SDL_APP_FAILURE;
            }
            printf("ass self-test OK (%s, SDL %d.%d.%d)\n",
                   ASS_VERSION_STRING,
                   SDL_VERSIONNUM_MAJOR(sdl_ver),
                   SDL_VERSIONNUM_MINOR(sdl_ver),
                   SDL_VERSIONNUM_MICRO(sdl_ver));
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
