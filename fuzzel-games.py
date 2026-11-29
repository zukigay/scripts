#!/usr/bin/env python3
import os
import subprocess
import sys
games_path=os.environ['HOME'] + "/Games"

# TODO add support for handling zip files and such
handlers = {
        ".exe": "wine",
        ".py": "python",
}


def get_selection(input_list, prompt="") -> str:
    """ Get selection from list """
    #lines = str(min(len(input_list), 8))
    with subprocess.Popen(
        #["fuzzel", "--dmenu", "-l", lines, "-p", prompt],
        ["fuzzel", "--dmenu", "-p", prompt],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    ) as fuzzel:
        selection = fuzzel.communicate(
            input=bytes("\n".join(input_list), 'utf-8'))[0]
        # change this to make it go up a folder instead
        if fuzzel.returncode != 0:
            return None
            #sys.exit(1)
        return selection.decode().strip()


def main():
    # TODO change working dir instead of this nonsense
    cur_path = games_path
    old_paths = [ ]
    while True:
        dir_list = os.listdir(cur_path)
        option_list = []
        for item in dir_list:
            item_path = cur_path + "/" + item 
            # if dir or executable file list
            if os.path.isdir(item_path):
                option_list.append(item + "/")
            elif os.access(item_path,os.X_OK):
                option_list.append(item)
            else:
                root,extension = os.path.splitext(item)
                if extension in handlers:
                    option_list.append(item)

        option_list = sorted(option_list)
        # actually get users option
        sel = get_selection(option_list)
        if sel == None:
            if len(old_paths) == 0:
                sys.exit(1)
            else:
                cur_path = old_paths.pop()
        else:
            sel_path = cur_path + "/" + sel 
            if os.path.isdir(sel_path):
                # selected folder 
                old_paths.append(cur_path)
                cur_path = sel_path
            else:
                root,extension = os.path.splitext(sel_path)
                if extension in handlers:
                    os.execvp(handlers[extension],[handlers[extension],sel_path])
                elif os.access(sel_path,os.X_OK):
                    os.execvp(sel_path,[sel_path])
                else:
                    raise Exception("Tried to run " + sel_path + " which has no handler")

if __name__ == "__main__":
    main()
