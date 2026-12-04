-- Gjør Gemini-fanen synlig: Chrome fram, vinduet øverst, fanen aktiv (vedlegg sendes ikke fra en skjult fane).
-- Bruk: osascript aktiver-fane.applescript <fane-id-fil>
on run argv
	set tid to do shell script "cat " & quoted form of (item 1 of argv)
	tell application "Google Chrome"
		repeat with w in windows
			set i to 0
			repeat with t in tabs of w
				set i to i + 1
				if ((id of t) as string) is tid then
					set active tab index of w to i
					set index of w to 1
					activate
					return "FANE AKTIV " & i
				end if
			end repeat
		end repeat
	end tell
	return "FANT IKKE FANEN"
end run
