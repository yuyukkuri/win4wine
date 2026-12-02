/* Explorer hosts the applet list. Each applet keeps its own DLL overrides
 * when its UI opens in a separate process. Names and icons come from the
 * same Windows 2000 media as Explorer. */
#include <windows.h>
#include <cpl.h>
#include <shellapi.h>

static const struct applet {
    const WCHAR *resources;
    UINT name, description;
    const WCHAR *program, *argument;
} applets[] = {
    {L"C:\\win2k\\native\\sysdm.cpl", 1, 2, L"C:\\win2k\\win2k-system.exe", NULL},
    {L"C:\\win2k\\res\\netshell.dll", 1060, 12032, L"C:\\win2k\\xptray.exe", L"connections"},
};

static void describe(const struct applet *applet, void *result)
{
    NEWCPLINFOW *wide = result;
    HMODULE source = LoadLibraryExW(applet->resources, NULL, LOAD_LIBRARY_AS_DATAFILE);
    HICON icon = NULL;
    if (source) ExtractIconExW(applet->resources, 0, &icon, NULL, 1);
    if (wide->dwSize == sizeof(*wide))
    {
        *wide = (NEWCPLINFOW){.dwSize = sizeof(*wide), .hIcon = icon};
        if (source)
        {
            LoadStringW(source, applet->name, wide->szName, ARRAYSIZE(wide->szName));
            LoadStringW(source, applet->description, wide->szInfo, ARRAYSIZE(wide->szInfo));
        }
    }
    else
    {
        NEWCPLINFOA *ansi = result;
        *ansi = (NEWCPLINFOA){.dwSize = sizeof(*ansi), .hIcon = icon};
        if (source)
        {
            LoadStringA(source, applet->name, ansi->szName, ARRAYSIZE(ansi->szName));
            LoadStringA(source, applet->description, ansi->szInfo, ARRAYSIZE(ansi->szInfo));
        }
    }
    if (source) FreeLibrary(source);
}

__declspec(dllexport) LONG CALLBACK CPlApplet(HWND window, UINT message, LPARAM index, LPARAM data)
{
    if (message == CPL_INIT) return TRUE;
    if (message == CPL_GETCOUNT) return ARRAYSIZE(applets);
    if ((ULONG_PTR)index >= ARRAYSIZE(applets)) return 0;
    const struct applet *applet = &applets[index];
    switch (message)
    {
    case CPL_INQUIRE:
        *(CPLINFO *)data = (CPLINFO){CPL_DYNAMIC_RES, CPL_DYNAMIC_RES, CPL_DYNAMIC_RES, 0};
        break;
    case CPL_NEWINQUIRE:
        describe(applet, (void *)data);
        break;
    case CPL_DBLCLK:
    case CPL_STARTWPARMSA:
    case CPL_STARTWPARMSW:
        ShellExecuteW(window, L"open", applet->program, applet->argument, NULL, SW_SHOWNORMAL);
        return message != CPL_DBLCLK;
    }
    return 0;
}
