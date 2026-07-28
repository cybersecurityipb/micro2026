suspects = {
    "A": {
        "name": "Harley Preston (43y)",
        "report": """
CASE FILE #01

Name: Harley Preston 
Age: 43
Occupation: Chef in Seagle Coffee & Kitchen

Background: 
- Has a prior conviction for domestic abuse on his ex wife
- Diagnosed with mental health conditions that caused the domestic abuse
- According to his colleagues, he owns a unusually large collection of kitchen knives.

Officer's Notes:
"His colleagues and neighbours said that he is an introverted and private person, but he is actually kind and caring especially after he took some therapy. Witnesses stated that he was seen entering Crimson Red Apartment on the murder day around 1 PM, bringing a medium-sized paper bag."
""",
        "chat": """
--- BeeTalk ---

--- Marco's Roomchat ---
[22/07/2026 07:41 AM]

Marco: "You'll be here today?"

Harley Preston: "Of course. The same as last week, right?"

Marco: "And don't bring the sushi knife again."

Harley Preston: "Got it. Never again."


--- Belinda's Roomchat ---
[20/07/2026 06.23 PM]

Harley Preston: "How are you? I just sent you some money. Can we meet please? I want to talk and make things up :("

Belinda: "I don't need you and your filthy money, bastard. Get away! There's nothing to make up."

Belinda blocked Harley Preston.
"""},
    "B": {
        "name": "Oliver Scott (35y)",
        "report": """
CASE FILE #02

Name: Oliver Scott 
Age: 35
Occupation: Delivery driver in Roswatch Express 

Background: 
- Knows every street and building
- No criminal record
- Can visit any building without suspicion 

Officer's Notes:
"Witnesses reported seeing him entering the victim's apartment one day before the body has discovered. But the security and residents claimed that almost everyday he visited the apartment to deliver some packages for residents, including the victim."
""",
        "chat": """
--- BeeTalk ---

--- Mr. Custo's Roomchat ---
[19/07/2026 05:40 PM]

Mr. Custo: "I need my package delivered ASAP."

Oliver Scott: "Again? May I know your package ID?"

Mr. Custo: "B00512AC. It's a Cherry Bomb toys for my CRAZY friend."

Oliver Scott: "Got it. Please wait until July 24th at the latest. The package will be delivered."

Mr. Custo: "Thanks."


--- Unknown's Roomchat ---
[22/07/2026 04:10 PM]

Unknown: "Hi. I need my package with the ID B10485GA to be delivered before 5 PM. It supposed to be here today at 2."

Oliver Scott: "Your package is on the way. Sorry for your inconvenience."

Unknown: "Okay."
"""
    },

    "C": {
        "name": "Laurence Kingsley (26y)",
        "report": """
CASE FILE #03

Name: Laurence Kingsley 
Age: 26
Occupation: Freelance Programmer

Background: 
- In the same class as the victim at Bramble University
- A smart student with 3.85 GPA
- Known to be jealous of the victim because of his intelligence and good looks

Officer's Notes:
"Besides his jealousy for the victim, students and lecturers at the university admitted that Laurence had a good relationship with the victim, even after they graduated. They were often seen studying or having lunch together. Laurence's friend said that Laurence planned to visit the victim's apartment between 21/07/2026 to 25/07/2026."
""",
        "chat": """
--- BeeTalk ---

--- Alfred's Roomchat ---
[18/07/2026 07:26 PM]

Laurence: "Hey. Are you free on Wed?"

Alfred: "Laurence! I have some work to do but I'll spare time for you. Wanna meet?"

Laurence: "Don't force yourself if you're busy. What about Thu? Or Friday?"

Alfred: "Thursday is good! I know a good place to eat."

Laurence: "I'll visit you first, then. Still in the same old apartment, huh?"

Alfred: "You know it. Come to my place around 3 PM."

Laurence: "See ya!"


--- Robert's Roomchat ---
[19/07/2026 03:34 PM]

Robert: "Hey. The Coscort Camping Club has a plan to go camp at Beverly Mountains. Join?"

Laurence: "I'd love to, but when?"

Robert: "From 21st to 25th of July."

Laurence: "Nah, I already have plan with Alfred."

Robert: "The same Alfred you were jealous of during college?"

Laurence: "He's a really inspiring friend. I learned a lot from him."

Robert: "Glad to hear, then."
"""
    }
}
def anon_chat():

    print("------ANON CHAT------")

    code = input("ENTER CODE: ")

    if code != "E2415":
        print("Invalid room.")
        print("")
        return

    print("\nPerson1: Name and place.")

    print("1. I need to know I'm not getting scammed.")
    print("2. Laurence Kingsley. Spark Avenue No. 34, Rosemary Street.")
    print("3. Harley Preston. Seagle Coffee & Kitchen parking lot.")

    choice = input("> ")

    if choice == "1":
        
        print("\nYou received delivery_history.pdf")
        print("""
---------------------------------------------------
| Name       | Receiver      | Status             |
---------------------------------------------------
| Ovnapn O   | Natryvan J     | Delivered          |
| Nyyvba O   | Nyserq P       | Delivered          |
| Uneevfba F | Byvivn C       | Ready to Deliver  |
| Znggurj O  | Wbuafba S      | Ready to Deliver  |
| Znex G     | Mrab Q         | Waiting Payment   |
---------------------------------------------------
""")


    elif choice == "2":

        print("\nLaurence Kingsley was found shot on his way home.")
        print("MISSION FAILED")
        print("")

    elif choice == "3":

        print("\nHarley Preston was found stabbed inside his car.")
        print("MISSION FAILED")
        print("")

def oliver_chat():

    print("\nOliver Scott")
    print("\nOliver: What package are you looking for?")
    print("1. I'm investigating Alfred Cuthbert's murder.")
    print("2. Game Console")
    print("3. Cherry Bomb toys")

    choice = input("> ")

    # INVESTIGATING

    if choice == "1":
        print("\nOliver: I don't know him personally. But I'll try my best. What can I help?")
        print("1. Witnesses saw you entering Crimson Red Apartment on July 22.")
        print("2. Your chat mentioned 'Cherry Bomb Toys' from Black Fox. I can't find the product anywhere.")

        investigate_choice = input("> ")
        if investigate_choice == "1":
            print("\nOliver: Yes. I was delivering some packages for the residents, including Alfred Cuthbert's. I visit the apartment pretty often.")
            print("1. Did you know what Alfred's package was?")
            print("2. Did you see him when you delivering his package?")
            
            investigate_choice_2 = input("> ")
            if investigate_choice_2 == "1":
                print("\nOliver: No. Why would I find out? You're not a real investigator. Weird.")
                print("Oliver went offline")
                print("")
                return
            
            if investigate_choice_2 == "2":
                print("\nOliver: No. I usually ring the bell, put the package in the mailbox, and just leave.")
                print("Oliver went offline")
                print("")
                return
        
        elif investigate_choice == "2":
            print("\nOliver: The package item was written 'Cherry Bomb Toys' from Black Fox. And it's not of my business. I'm just delivering it. Now if you'll excuse me.")
            print("Oliver went offline")
            print("")
            return

    # GAME CONSOLE

    elif choice == "2":

        print("\nOliver: There are more than one game console packages.")
        print("Oliver: Can you give me your order ID?")
        print("1. B00512AC")
        print("2. B10485GA")
        print("3. I don't know")

        order = input("> ")

        if order in ["1", "2"]:
            print("\nOliver: Unfortunately, the package has been delivered and it's not a game console.")
            print("Oliver Scott went offline.")
            print("")
            return

        elif order == "3":
            print("\nOliver: You can check it in your Roswatch Express Mobile receipt.")
            print("Oliver Scott went offline.")
            print("")
            return

    # CHERRY BOMB

    elif choice == "3":

        print("\nOliver: I see.")
        print("Oliver: Referral?")

        print("1. Black Fox")
        print("2. Marco")
        print("3. Nobody")

        referral = input("> ")

        # --------------------------

        if referral == "1":

            print("\nOliver: Delivery destination?")
            print("1. I'll tell you later.")
            print("2. I haven't decided yet.")

            dest = input("> ")

            if dest == "1":

                print("\nOliver: AnonChat. Code E2415. 15 minutes from now.")
                print("")

                anon_chat()

            elif dest == "2":

                print("\nOliver: Come back when you have a name.")
                print("Oliver Scott went offline.")
                print("")
                return

        elif referral == "2":

            print("\nOliver: Sorry. Wrong number.")
            print("Oliver Scott went offline.")
            print("")
            return

        elif referral == "3":

            print("\nOliver Scott went offline.")
            print("")
            return

def harley_chat():
    print("\nHarley Preston")
    print("\nHarley: Belinda, is that you?")
    print("1. No, I'm investigating Alfred Cuthbert's murder.")
    print("2. No, I'm asking if you open food delivery or not.")

    choice = input("> ")

    if choice == "1":
        print("\nHarley: Oh... so you're not Belinda. But I already talked to the police. Why are you asking me?")
        print("1. You were seen entering Crimson Red Apartment the day the victim was murdered.")
        print("2. People said you have an unusually large collection of knives.")
        suspicion = input("> ")

        if suspicion == "1":
            print("\nHarley: I was visiting Marco. He wanted to learn some recipes from me.")
            print("1. Then, what was inside the medium-sized paper bag?")
            print("2. May I investigate Marco?")

            evidence = input("> ")
            if evidence == "1":
                print("\nHarley: It was some kitchen tools that I brought from home. You can investigate my house and Marco's apartment if you're not sure.")
                print("// You investigated Harley's house.")
                print("// Nothing unusual.")
                print("// He is completely innocent.")
                print("")
                return

            elif evidence == "2":
                print("\nHarley: Yes. Here's Marco's number. 0123456789")
                print("// You investigated Marco and searched throughout his house.")
                print("// Nothing unusual.")
                print("// He is completely innocent.")
                print("")
                return

        # Knife accusation
        elif suspicion == "2":
            print("\nHarley: Well, I'm a chef. I put a lot of interest into how different knives can affect cooking. That's probably why.")
            print("// You investigated Harley's house and colleagues.")
            print("// Nothing unusual.")
            print("// Harley Preston is completely innocent.")
            print("")
            return

    # FOOD DELIVERY ROUTE
    elif choice == "2":
        print("\nHarley: Oh... so you're not Belinda. I don't open food order or delivery yet. But I do have a plan for it. Thanks for your interest.")
        print("Harley went offline.")
        print("")
        return

def laurence_chat():
    print("\nLaurence King")
    print("\nLaurence: Who is this?")
    print("1. I'm investigating Alfred Cuthbert's murder.")
    print("2. I'm looking for freelance programming services.")

    choice = input("> ")
    if choice == "1":
        print("\nLaurence: Alfred Cuthbert? I still can't believe he's gone. Yes. I'll help if I can.")
        print("1. People said you were jealous of him.")
        print("2. You planned to visit Alfred on 23rd of July.")

        investigate_choice = input("> ")

        if investigate_choice == "1":
            print("\nLaurence: Yes. But it was long ago when we were college. I realized that it was not healthy to be jealous of anyone. So i tried to befriend him and we were close since then. He was such a kind and smart friend. Oh, Alfred..")
            print("1. Is it true that you used to hate him back then?")
            print("2. Do you know anyone that will likely be the murderer?")

            investigate_choice_2 = input("> ")
            if investigate_choice_2 == "1":
                print("\nLaurence: No. Some people thought that way, but it was not true at all. I never hate him. Never. ")
                print("Laurence went offline.")
                print("")
                return

            elif investigate_choice_2 == "2":
                print("\nLaurence: Alfred is such a kind man. I can't think of any person that murdered him. His soul is so pure.")
                print("Laurence went offline.")
                print("")
                return
        
        elif investigate_choice == "2":
            print("\nLaurence: Yes. We planned to hang out after not seeing each other for two months.")
            print("1. His estimated time of death is July 22 at 04:21 PM. Did he say anything to you around that time?")
            print("2. How did you find out he was murdered?")

            investigate_choice_2 = input("> ")
            if investigate_choice_2 == "1":
                print("\nLaurence: We talked on Discord around 2 PM for like 20 minutes I guess. There's nothing unusual on his voice or behaviour or words.")
                print("Laurence went offline.")
                print("")
                return
            
            elif investigate_choice_2 == "2":
                print("\nLaurence: Well. He didn't reply to my chat or answering my call. I called him twice on July 23 around 9 AM but there was no answer")
                print("Laurence: But Alfred was kind of a slow-respon person. Because he was too busy on other things outside phone. So I didn't think much.")
                print("Laurence: And it was around 3:10 PM when I came to his apartment and saw police line everywhere. That's when I knew he was gone... forever. Sorry.. I.. I can't.")
                print("Laurence went offline.")
                print("")
                return

    elif choice == "2":
        print("\nLaurence: Sure! Here's my portfolio: geethup.com/laurenceking. Contact me anytime. I'm looking forward.")
        print("Laurence went offline.")
        print("")
        return

def investigate(choice):

    if choice == "A":
        harley_chat()

    elif choice == "B":
        oliver_chat()

    elif choice == "C":
        laurence_chat()

try:
    while True:
        print("\nSUSPECT LIST")

        for key, suspect in suspects.items():
            print(f"{key}. {suspect['name']}")

        print("Q. Quit")

        choice = input("\nType (A/B/C): ").upper()

        if choice == "Q":
            break

        if choice not in suspects:
            print("Invalid choice.")
            continue

        while True:

            print(suspects[choice]["name"])

            print("1. Police Report")
            print("2. Chat Logs")
            print("3. Investigate")
            print("4. Back")

            menu = input("\nType (1/2/3/4): ")

            if menu == "1":
                print("\n" + suspects[choice]["report"])

            elif menu == "2":
                print("\n" + suspects[choice]["chat"])

            elif menu == "3":
                investigate(choice)

            elif menu == "4":
                break

            else:
                print("Invalid choice.")

except KeyboardInterrupt:
    pass