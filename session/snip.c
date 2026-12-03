/* Handle the clipboard shortcuts when Wine has the keyboard. */
#include <windows.h>
#include <shellapi.h>
#include <stdio.h>

enum { CAPTURE = 1, HISTORY };

static void launch(WCHAR *command)
{
    STARTUPINFOW si = { .cb = sizeof(si) };
    PROCESS_INFORMATION pi;

    if (CreateProcessW(L"Z:\\usr\\bin\\env", command, NULL, NULL, FALSE,
                       CREATE_NO_WINDOW, NULL, NULL, &si, &pi))
    {
        CloseHandle(pi.hThread);
        CloseHandle(pi.hProcess);
    }
}

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE previous, WCHAR *command, int show)
{
    WCHAR script[32768], enabled[2];
    DWORD count;
    BOOL registered = FALSE;
    WCHAR capture[32768];
    WCHAR history[] = L"/usr/bin/env xfce4-popup-clipman";
    MSG message;
    int length = -1;

    (void)instance;
    (void)previous;
    (void)command;
    (void)show;
    count = GetEnvironmentVariableW(L"WIN4WINE_SNIP_SCRIPT", script, ARRAYSIZE(script));
    if (count && count < ARRAYSIZE(script))
        length = swprintf(capture, ARRAYSIZE(capture), L"/usr/bin/env \"%ls\"", script);
    if (length > 0 && length < (int)ARRAYSIZE(capture))
        registered = RegisterHotKey(NULL, CAPTURE, MOD_WIN | MOD_SHIFT | MOD_NOREPEAT, 'S');
    if (GetEnvironmentVariableW(L"WIN4WINE_CLIP_HISTORY", enabled, ARRAYSIZE(enabled)) == 1 && enabled[0] == '1')
        registered |= RegisterHotKey(NULL, HISTORY, MOD_WIN | MOD_NOREPEAT, 'V');
    if (!registered) return 1;
    while (GetMessageW(&message, NULL, 0, 0) > 0)
    {
        if (message.message != WM_HOTKEY) continue;
        if (message.wParam == CAPTURE) launch(capture);
        if (message.wParam == HISTORY) launch(history);
    }
    return 0;
}
