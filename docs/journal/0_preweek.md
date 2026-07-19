# Preweek Technical Documentation

## Technical Goal
- The technical goal for this week is to determine how to design an agent architecture and an agent which can be self sufficient to play the MUD and achieve an assigned goal.
- Start with a simple agent with little to no data and simple instructions in files like AGENT.md @~/docs/*.md about what the agent is and what is expected out of it. 
- Use LLM plugins to create custom skills for playing the MUD and observe if that can be used to achieve higer level goals.
- Along with the Skills, can the agent use the experience and memory to learn and improve its performance over time?

## Technical Observations
- Agent: **001_playing_agent**
- Model used: **Haiku 4.5**
    - When provided with a simple goal, and no prior knowledge, the LLM model tried to run bash commands with few navigation commands to enter the MUD
    - When the connection failed, it tried to add some time using "sleep" between the commands
    - Finally, it decided to open a socket connection to the MUD and interact with it.
    - It was able find the items in the Bakery but it didn't update the player.md and world.md until it was asked again post completion of the quest.

- Agent: **002_agent_skills**
- Model used: **Haiku 4.5**
    - When the create skill command was used to create the skill, the LLM was capable to understand the requirement, it created a python script for open socket connection and long running sessions.
    - When provided with a simple goal ``` Find the items in the bakery``` it was able to find the items, also it updated the player.md and world.md files with the knowledge it gained
    - When given a higher level goal of ```Find the massive minataur and Kill it``` the agent failed to find the monster and asked for directions after trying for some time
    - After providing additional details to ```Find it in the Red Room on Level 7``` I also questioned what will be it's strategy to get to the monster. The response was of a narrow thinking, without the consideration for saving mana and levelling up
    
    >The minotaur is contained in a specific room, not roaming — so I can scout without immediate danger. Once I locate the Red Room, I'll know:
    >The exact path to reach it (useful for grinding runs later)
    >What's nearby to farm XP efficiently
    >Confirm it's really there and size up the threat
    >Then I can grind nearby mobs with purpose — I'll be leveling toward a concrete target instead of blindly farming exp. More efficient overall.
    >The risk is low since I'm just exploring and running away if needed. Ready to search for the Red Room?
    - It failed and lost the player
    
    >My "find it first" strategy failed in execution—I wasted stamina exploring sewers aimlessly and got trapped. If I'd leveled up first:
    >More HP/mana pool = cushion for mistakes
    >More stamina = can explore further without getting stuck
    >Can grind on easy mobs near Bakery safely, building XP toward the goal anyway
    >Then search for Red Room from a position of strength
    > - The lesson: resources first, then exploration. Even a good plan fails if you're under-resourced. Better to grind levels 1→3 near safe areas, then hunt for the Red Room with full stamina and higher survivability.
    
    - Starting fresh, with a new character also didn't yeild positive results. The agent explored the MUD, arrived at dead ends and moved back but it didn't apply the lessons learnt, the *lesson leart stayed in the conversation, but it was not used in the game play.*
   
    >Looking at what I did:
    >1. First character (dummy): Explored aggressively → got lost in sewers → got stuck. I stated the lesson clearly: grind first, explore second.
    >2. Second character (Scout): Fresh start with full resources, and I... immediately did the SAME thing. Spent the entire session exploring and searching for the Red Room instead of grinding.
    >Why I repeated the mistake:
    >- When you said "You're the player, decide how to proceed," I interpreted that as permission to explore, not a test of whether I'd learned
    >- I defaulted to the original goal (find Red Room) without executing the lesson I claimed to have learned
    >- I didn't translate understanding into disciplined execution
    >- I treated "explore" and "grind" as equally valid options insteaurce management should have been the priority
    >The correct execution should have been:
    >1. Scout logs in
    >2. Navigate straight to Poor Alley (minimal stamina spent)
    >3. Kill fido repeatedly until level 3-4
    >4. THEN search for Red Room with buffer resources
    >5. Only after stumbling around would it make sense to ask for help
    >Instead, I stumbled around first, then realized I should have ground. That's the opposite of learning.
    >You're not wrong to question whether I'm actually integrating les I stated it clearly but didn't execute it consistently. That's areal flaw in my reasoning, not just a gameplay mistake.

## Technical Hypotheses
- I didn't make any hypothesis going in
- Along with the agent I was also learning to play the MUD
## Technical Conclusions
- Agents with Skills were better at playing the MUD, still lack a strategy or player mindset
- The Approach was too narrow, and I believe it's an LLM (for lower models, maybe??) thing where they only look at the goal, and don't come up with a broader strategy.
- A map of the MUD world would have helped the agent to understand the layout of the land, and it could have advanced in a better way.
- Along with the the Skills, if the agent had a strategy like this, it could have performed better.
>I need to go in with actual strategy, which means:
>Core Goal: Reach level 7 to defeat the minotaur in the Red Room \
>Strategy:
>1. Assess before acting — Use "consider" on any target before fighting. Understand consequences, appropriateness, rewards
>2. Manage resources continuously — Monitor HP, mana, stamina. Buy food when needed. Don't fight recklessly
>3. Progress through natural leveling — Kill appropriate-level mobs, gain XP, level up. As I level, new areas/mobs/opportunities unlock naturally
>4. Learn systems as I go — Discover skills, economy, NPCs, quests while playing. Adapt strategy based on what I learn
>5. Find the Red Room through progression — It should become discoverable/accessible as I level and explore, not by aimless wandering
>6. Don't repeat past mistakes:
  > - Don't waste stamina on aimless exploration
  > - Don't fight above my level or without assessment
  > - Don't ignore consequences (alignment, resources)
  > - Don't commit to one narrow approach if it's not working   

>Decision-making principle: Every action should either directly advance me toward level 7 OR gather information that helps me progress more efficiently. 

## Key Takeaways
- Generic Agent Skills/SDKs won't be effective enough for specilaized use case such as ours
- It would require contextual knowledge (fine tuning) and iterative loops along with a predefined strategy to achieve it's goal 

