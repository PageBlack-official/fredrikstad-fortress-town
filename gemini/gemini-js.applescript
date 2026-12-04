-- Kjorer JavaScript i en egen Gemini-fane i Google Chrome.
-- Bruk: osascript gemini-js.applescript <js-fil | NY> <fil som husker fane-id>
on run argv
	set jsPath to item 1 of argv
	set idPath to item 2 of argv
	set wantedId to ""
	try
		set wantedId to do shell script "cat " & quoted form of idPath
	end try
	set nyFane to false
	tell application "Google Chrome"
		set t to missing value
		if wantedId is not "" then
			repeat with w in windows
				repeat with tb in tabs of w
					if ((id of tb) as text) is wantedId then
						set t to tb
						exit repeat
					end if
				end repeat
				if t is not missing value then exit repeat
			end repeat
		end if
		if t is missing value then
			set t to make new tab at end of tabs of front window with properties {URL:"https://gemini.google.com/app"}
			set wantedId to ((id of t) as text)
			set nyFane to true
		end if
	end tell
	if nyFane then
		do shell script "printf %s " & quoted form of wantedId & " > " & quoted form of idPath
		delay 6
	end if
	if jsPath is "NY" then
		tell application "Google Chrome" to set URL of t to "https://gemini.google.com/app"
		return "ny"
	end if
	set js to read (POSIX file jsPath) as «class utf8»
	tell application "Google Chrome" to return execute t javascript js
end run
