import colorama

def print_banner():
    print(colorama.Fore.LIGHTYELLOW_EX + r"""
                              _               
                             | |              
__  _____ ___ _ __  _ __ ___ | |__   ___ _ __ 
\ \/ / __/ __| '_ \| '__/ _ \| '_ \ / _ \ '__|
 >  <\__ \__ \ |_) | | | (_) | |_) |  __/ |   
/_/\_\___/___/ .__/|_|  \___/|_.__/ \___|_|   
             | |                              
             |_|                              
                        """ + colorama.Style.RESET_ALL + "<https://github.com/connorjaydunn/xssprober>")

def print_disclaimer():
    print(colorama.Fore.LIGHTRED_EX + """
[!] The developer is not responsible for any illegal use.
    By using this software, you agree to use it responsibly
    and legally, and you assume full responsibility for any
    consequences that may arise.
    """ + colorama.Style.RESET_ALL)
