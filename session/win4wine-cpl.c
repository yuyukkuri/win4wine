/* Control Panel entries for Win4Wine and the Win2k shell. */
#include <windows.h>
#include <cpl.h>
#include <shellapi.h>
#include "win4wine-cpl.h"

static HINSTANCE module;

static const CPLINFO applets[] = {
    {IDI_W4W_SETTINGS, IDS_SETTINGS, IDS_SETTINGS_INFO, 0},
};

HICON win4wine_icon(void)
{
    return LoadIconW(module, MAKEINTRESOURCEW(IDI_W4W_SETTINGS));
}

BOOL WINAPI DllMain(HINSTANCE instance, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) module = instance;
    return TRUE;
}

__declspec(dllexport) LONG CALLBACK CPlApplet(HWND window, UINT message, LPARAM index, LPARAM data)
{
    if (message == CPL_INIT) return TRUE;
    if (message == CPL_GETCOUNT) return ARRAYSIZE(applets);
    if (index < 0 || (ULONG_PTR)index >= ARRAYSIZE(applets)) return 0;
    const CPLINFO *entry = &applets[index];
    switch (message)
    {
    case CPL_INQUIRE:
        *(CPLINFO *)data = *entry;
        break;
    case CPL_NEWINQUIRE:
    {
        /* Older shells can supply the ANSI structure. A zeroed buffer is
         * the legacy form; use Unicode when the host declares its size. */
        NEWCPLINFOW *wide = (NEWCPLINFOW *)data;
        if (wide->dwSize == sizeof(*wide))
        {
            ZeroMemory(wide, sizeof(*wide));
            wide->dwSize = sizeof(*wide);
            wide->hIcon = win4wine_icon();
            LoadStringW(module, entry->idName, wide->szName, ARRAYSIZE(wide->szName));
            LoadStringW(module, entry->idInfo, wide->szInfo, ARRAYSIZE(wide->szInfo));
        }
        else
        {
            NEWCPLINFOA *ansi = (NEWCPLINFOA *)data;
            ZeroMemory(ansi, sizeof(*ansi));
            ansi->dwSize = sizeof(*ansi);
            ansi->hIcon = win4wine_icon();
            LoadStringA(module, entry->idName, ansi->szName, ARRAYSIZE(ansi->szName));
            LoadStringA(module, entry->idInfo, ansi->szInfo, ARRAYSIZE(ansi->szInfo));
        }
        break;
    }
    case CPL_DBLCLK:
    case CPL_STARTWPARMSA:
    case CPL_STARTWPARMSW:
        win4wine_properties(window, module);
        return message != CPL_DBLCLK;
    }
    return 0;
}
