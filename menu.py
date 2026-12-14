import os
import webbrowser
from colorama import Fore, Style, init
import pyfiglet
from scanner import find_extensions
from analyzer import analyze_manifest
from firefox_scanner import find_extensions as find_firefox_extensions
from firefox_analyzer import analyze_firefox_extension

init(autoreset=True)

RISK_COLOR = {"HIGH": Fore.RED, "MEDIUM": Fore.YELLOW, "LOW": Fore.GREEN}


def clear():
    os.system("clear")


def banner():
    clear()
    print(Fore.CYAN + pyfiglet.figlet_format("ExtAudit", font="slant"))
    print(Fore.CYAN + "=" * 60)
    print(Fore.WHITE + " Browser Extension Permission Auditor" + Fore.GREEN + "  v1.0")
    print(Fore.WHITE + " Author : " + Fore.YELLOW + "nikhileshk0375-hash")
    print(Fore.CYAN + "=" * 60 + "\n")


def menu():
    print(Fore.GREEN + " [1] " + Fore.WHITE + "Scan Chrome/Chromium extensions")
    print(Fore.GREEN + " [2] " + Fore.WHITE + "Scan Firefox extensions")
    print(Fore.GREEN + " [3] " + Fore.WHITE + "Look up an extension's store page")
    print(Fore.GREEN + " [0] " + Fore.WHITE + "Exit")
    print(Fore.CYAN + "-" * 60)


def show_result(result):
    if "error" in result:
        print(Fore.RED + "Error reading " + result["id"] + ": " + result["error"])
        return

    color = RISK_COLOR[result["risk"]]
    print("")
    print(Fore.WHITE + Style.BRIGHT + result["name"] + Style.RESET_ALL + Fore.WHITE + " (v" + str(result["version"]) + ")")
    print(color + Style.BRIGHT + "RISK: " + result["risk"] + Style.RESET_ALL + Fore.WHITE + " (score " + str(result["risk_score"]) + ")")
    print(Fore.WHITE + "Store page: " + Fore.CYAN + result["store_url"])

    if result["has_all_urls"]:
        print(Fore.YELLOW + "  (warning) Can read/modify data on ALL websites you visit")
    elif result.get("scoped_origins"):
        print(Fore.GREEN + "  (info) Access limited to: " + ", ".join(result["scoped_origins"]))

    if result.get("is_known_reputable"):
        print(Fore.CYAN + "  (info) Known extension: " + str(result["trust_note"]))

    for perm in result["high_risk_found"]:
        explanation = result["explanations"].get(perm, "")
        print(Fore.RED + "  [HIGH] " + perm + ": " + explanation)

    for perm in result["medium_risk_found"]:
        explanation = result["explanations"].get(perm, "")
        print(Fore.YELLOW + "  [MEDIUM] " + perm + ": " + explanation)

    if not result["has_all_urls"] and not result["high_risk_found"] and not result["medium_risk_found"]:
        print(Fore.GREEN + "  No concerning permissions found")


def print_summary(results):
    high_count = 0
    medium_count = 0
    low_count = 0
    for r in results:
        if r.get("risk") == "HIGH":
            high_count += 1
        elif r.get("risk") == "MEDIUM":
            medium_count += 1
        elif r.get("risk") == "LOW":
            low_count += 1

    print("")
    print(Fore.CYAN + "-" * 60)
    print(Fore.WHITE + "Summary: " + Fore.RED + str(high_count) + " HIGH" + Fore.WHITE + ", " + Fore.YELLOW + str(medium_count) + " MEDIUM" + Fore.WHITE + ", " + Fore.GREEN + str(low_count) + " LOW")


def scan_chrome():
    extensions = find_extensions()
    if not extensions:
        print(Fore.YELLOW + "No Chrome/Chromium extensions found.")
        return

    print(Fore.CYAN + "Scanning " + str(len(extensions)) + " extension(s)...")
    print("")
    print(Fore.CYAN + "-" * 60)

    results = []
    for ext_id, path in extensions:
        results.append(analyze_manifest(ext_id, path))

    results_sorted = sorted(results, key=lambda x: x.get("risk_score", 0), reverse=True)
    for r in results_sorted:
        show_result(r)

    print_summary(results)


def scan_firefox():
    extensions = find_firefox_extensions()
    if not extensions:
        print(Fore.YELLOW + "No Firefox extensions found.")
        return

    print(Fore.CYAN + "Scanning " + str(len(extensions)) + " Firefox extension(s)...")
    print("")
    print(Fore.CYAN + "-" * 60)

    results = []
    for ext_id, data in extensions:
        results.append(analyze_firefox_extension(ext_id, data))

    results_sorted = sorted(results, key=lambda x: x.get("risk_score", 0), reverse=True)
    for r in results_sorted:
        show_result(r)

    print_summary(results)


def lookup_unknown():
    chrome_extensions = find_extensions()
    firefox_extensions = find_firefox_extensions()

    combined = []
    for ext_id, path in chrome_extensions:
        result = analyze_manifest(ext_id, path)
        combined.append(("chrome", ext_id, result))
    for ext_id, data in firefox_extensions:
        result = analyze_firefox_extension(ext_id, data)
        combined.append(("firefox", ext_id, result))

    if not combined:
        print(Fore.YELLOW + "No extensions found.")
        return

    print(Fore.CYAN + "\nYour installed extensions:\n")
    index = 1
    for browser, ext_id, result in combined:
        known_tag = ""
        if result.get("is_known_reputable"):
            known_tag = " (already known)"
        browser_label = "[Chrome]" if browser == "chrome" else "[Firefox]"
        print(Fore.GREEN + "[" + str(index) + "]" + Fore.WHITE + " " + browser_label + " " + str(result.get("name")) + known_tag)
        index += 1

    choice = input(Fore.CYAN + "\nEnter a number to open its store page (or press Enter to skip): " + Fore.WHITE).strip()
    if choice.isdigit() and 1 <= int(choice) <= len(combined):
        browser, ext_id, result = combined[int(choice) - 1]
        url = result["store_url"]
        print(Fore.CYAN + "Opening: " + url)
        try:
            webbrowser.open(url)
        except Exception as e:
            print(Fore.RED + "Could not open browser: " + str(e))
            print(Fore.WHITE + "Visit manually: " + url)


def main():
    while True:
        banner()
        menu()
        choice = input(Fore.CYAN + " Select an option: " + Fore.WHITE).strip()
        if choice == "0":
            print(Fore.CYAN + "\nGoodbye!\n")
            break
        elif choice == "1":
            scan_chrome()
        elif choice == "2":
            scan_firefox()
        elif choice == "3":
            lookup_unknown()
        else:
            print(Fore.RED + "Invalid option.")
        input(Fore.CYAN + "\nPress Enter to continue...")


main()
