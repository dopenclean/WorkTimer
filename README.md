# Work Hours Tracker

A simple desktop app for tracking your work hours. You know, the kind of thing you probably should've been doing all along but never got around to.

## What It Does

Look, it's pretty straightforward. You start a timer when you begin working, stop it when you're done. The app saves everything to a JSON file so you can see how much you've actually been working. Sometimes the numbers are... let's just say they're revealing.

It runs in your system tray. You can minimize it and forget about it. Well, not completely forget about it, because that defeats the purpose. But you know what I mean.

## Features

The basics are covered:
- Start and stop tracking with a button
- Pause when you need to take a break or pretend you're still working
- View your work history with filters for different time periods
- Delete sessions if you accidentally left it running overnight (we've all been there)
- System tray integration so it doesn't clutter your taskbar
- Everything saves automatically to JSON

The interface is black and gold. Because why not.

## Requirements

Here's what you need. Don't worry, it's not much:

```bash
Python 3.8 or higher
PySide6
```

That's it. PySide6 is doing most of the heavy lifting here.

## Installation

### If You Just Want to Use It

1. Clone this repository or download it as a ZIP
2. Install the required package:
   ```bash
   pip install PySide6
   ```
3. Put your icon file in the same folder as the script. Name it `app_icon.png`. If you don't have one, the app will still work, it'll just use a generic icon. Not the end of the world.
4. Run it:
   ```bash
   python time_tracker.py
   ```

### If You Want a Standalone Executable

Because let's be honest, you probably don't want to open a terminal every time you need to track your hours.

First, install PyInstaller:
```bash
pip install pyinstaller
```

Then navigate to where you saved the script and run this:

For Windows:
```bash
pyinstaller --onefile --windowed --icon=app_icon.png --add-data "app_icon.png;." --name "WorkHoursTracker" time_tracker.py
```

For Mac or Linux:
```bash
pyinstaller --onefile --windowed --icon=app_icon.png --add-data "app_icon.png:." --name "WorkHoursTracker" time_tracker.py
```

Note that semicolon versus colon thing. It matters. Don't ask me why.

Your executable will be in the `dist` folder. Just move it wherever you want. Desktop, Applications folder, wherever you keep your frequently-used apps.

## How to Actually Use This Thing

### Starting a Session

Open the app. Click "Start". That's... that's pretty much it. The timer starts counting.

You'll see the time ticking up in that big display in the middle. The app also shows you how much you've worked today, which can be either motivating or depressing depending on the day.

### Pausing

Need to take a lunch break? Step away for a bit? Click "Pause". The timer stops but doesn't reset. When you come back, click "Resume" and it picks up where it left off.

The pause time gets tracked separately, by the way. So you can see how much time you actually spent paused. Again, sometimes revealing.

### Stopping

When you're done for the day, or done with that work session, click "Stop". The session gets saved to `work_hours.json` automatically. You don't have to do anything else.

The timer resets and you can start a new session whenever.

### Viewing History

Click "View History" to see all your past sessions. You can filter by:
- Today
- Last 2 days
- Last 7 days
- Last 30 days
- All time
- Custom date range if you're feeling specific

There's a summary at the top showing total hours, number of sessions, and average session length. Use this information responsibly.

### Deleting Sessions

Made a mistake? Left it running all night? There's a "Delete" button for each session in the history view. Click it, confirm, and it's gone. The JSON file updates automatically.

### System Tray Stuff

When you close the window with the X button, the app doesn't actually quit. It just hides in your system tray. That's intentional.

Double-click the tray icon to bring it back up. Right-click for options:
- Show - brings the window back
- Hide - minimizes it again
- Exit - actually closes the app

If you have a timer running and try to exit, it'll ask if you want to save the session first. Because losing hours of tracked time would be unfortunate.

## Where Your Data Lives

Everything gets saved to `work_hours.json` in the same folder as the app. It's just a text file, so you can open it and look at it if you want. Or back it up. Or analyze it with other tools.

Each session stores:
- Date
- Start time
- End time
- Total seconds worked
- Total hours (rounded to 2 decimals)
- Pause time in seconds

Pretty standard stuff.

## Customizing

The code is straightforward if you want to modify anything. The UI is built with PySide6, colors are defined in the stylesheets. If you don't like black and gold, you can change it. I won't judge.

Well, I might judge a little. But you won't know about it.

## Troubleshooting

### The icon doesn't show up

Make sure `app_icon.png` is actually in the same folder as the script. And that it's actually a PNG file. Sometimes file extensions lie.

If you're building an executable and the icon still doesn't work, try converting your image to `.ico` format first. There are free online converters for this.

### The app won't start

Check that you have PySide6 installed:
```bash
pip list | grep PySide6
```

If it's not there, install it:
```bash
pip install PySide6
```

### The executable is huge

Yeah. That's normal with PyInstaller. It bundles Python and all the libraries into one file. My build comes out to around 80-100MB. It's not elegant, but it works.

If file size really bothers you, there are ways to optimize it. But honestly, with modern hard drives, does it really matter?

### It's not saving my sessions

Check that you have write permissions in the folder where the app lives. The JSON file needs to be created and updated. If you put the app somewhere protected, Windows or Mac might not let it write files.

## Contributing

Feel free to fork it, modify it, whatever. If you make improvements, submit a pull request. I'm open to suggestions.

Just keep it simple. The whole point is that it's straightforward.

## License

MIT or something. Use it however you want. I'm not going to chase you down.

## Final Thoughts

This started because I realized I had no idea how much I was actually working versus how much I thought I was working. Turns out the answer was uncomfortable.

But now I know. And if you use this, you'll know too.

Whether that's a good thing or not... well, that's up to you to decide.