/*
 * ASS (Advanced Streaming Software) - Minimal UI/i18n Library (libass-ui)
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

#define ASS_UI_BUILD 1
#include "ass/ass_i18n.h"

ASS_UI_API const char* ass_i18n_gettext(const char* msgid)
{
    return msgid;
}

ASS_UI_API const char* ass_i18n_ngettext(const char* singular, const char* plural, unsigned long count)
{
    return (count == 1) ? singular : plural;
}
