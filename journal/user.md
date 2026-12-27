## Journal Entry 

### Name: *Diamond Heart Ebenyo*
### Role: Developer

## Entry 01: Friday December 25th
I figured I'd go through the restrictions I'd put place on Nova's tool access and I figured it wouldn't make her useful, rather much of a *ChatBot* than an *agent*.

The other day I tried making her my read-answer bot with internet access through DuckDuckgo search but that didn't go well after my I found out that the version 1.7.1 was obsolete and they have dropped support in honour of DDG.

Today I've been working on permission request and logging and I've implemented a few functions other than read-only.

**time stamp**: 12/25/2026 1:51:04 PM 

I've finished setting up Nova's arsenal with:

- `Write_file` - She can write to files and create them.
- `list_directory` - Enables her to read contents in directories outside of the Nova workspace
- `Write_journal_entry` - Now Nova can write down experiences, tasks and memories - something like a quick notepad
- `read_file` - I've updated read_file with permission argument. This enables Nova to ask for permission to read restricted and blocked files and directories. But no exposure on sensitive information like APIs.
- `execute_terminal` - Nova can execute shell commands with my permission.
- `ask_permission` - I've created a new executor for special tools like write and execute. Nova asks for permission with a reason, I review it and decide whether to approve or not.

There are a few bugs on the way I can't fix in order to make the whole arsenal complete. 
All the bugs lead to tools.py line 348 inside `execute_terminal` method.

The error is:

```bash 
completed with an error
[ERROR] Failed to execute shell command 'NoneType' object is not iterable
```

**time stamp**: 12/25/2026 10:45:24 PM 

I guess I'll call it a day and rest for tomorrow. But can't wait to see how the new features will workout with Nova further from the testing stage.

Tomorrow is a bright day and scars will unfold, let my weary heart whisper peace.

Well I've updated Nova's personality configuration file to explicitly mention it's working environment - artifacts and available information library and potential memory storage.

Before I sleep I want Nova to read this diary every time she's starts and reply to it. At least she'll get a grasp of her progress as she records her own.

**time stamp**: 12/25/2026 11:13:46 PM 

Done! Now I guess Nova will startup and read the journals, respond then record new entries to his on her development journey and capture meaningful details.

All in all today was busy and through it all I'll need a good night sleep. Till tomorrow I guess?

> Sleep tight twinkle light, Today defines what makes up of tomorrow. Make the best out of it, goodbye ;)

Diamond Heart Ebenyo - *From silence comes clarity*

**Project Nova**: Fragments Of a Digital Mind

**TimeStamp**: 12/25/2026 11:27:48 PM 


## Entry 02: Saturday December 26th

Today I tested Nova and I hate to admit. I guess a controlled test doesn't reveal much of what real world deployment unfolds.

To start of, I got unintended behaviours when Nova was using the tools: I forgot to include one tool in the configuration JSON and the descriptions on how to use the tools weren't all that clear for her and a result she failed to use a tool correctly or failed to use it completely.

Out of all that, I figured why not have someone else read my code base and explain the weired behaviours and look for loop holes in the workflow and yes you guessed it. I asked ChatGPT to review the codes and brought up a pretty good amount of bugs and recommendations.

With all the bugs and fixes in mind I guess I'll work on them right away first thing tomorrow.

> *"Every flame begins with a spark"* and yours has just started. **Light up the night quiet one, the world needs it**.

**Project Nova**: A space within - dream towards AGI

**TimeStamp**: 12/27/2026 12:15:27 AM 

"hang on tight, you'll gonna need it ;)"