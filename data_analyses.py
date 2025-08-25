
# Import required modules.
# numpy is imported solely for computing means and CIs. 
from datetime import datetime
import numpy as np 
from data_transformations import * 


def mean_ci(data):
    """Calculates mean and 95% confidence interval (CI) for 
    a given dataset. Input: list of numerical values. Output:
    returns tulpe with the following information in this order: 
    mean, lower CI, upper CI. Assumes normal distribution of data. 
    """
    mean_value = np.mean(data)
    std_dev = np.std(data, ddof=1) 
    n = len(data)
    error_margin = 1.96 * (std_dev / np.sqrt(n))
    lower_ci = mean_value - error_margin
    upper_ci = mean_value + error_margin

    return mean_value, lower_ci, upper_ci


# The two functions below are implemented in Part 1. 
def count_cheaters(team_ids, cheaters_data):
    """Counts the number of cheaters for each team 
    across all matches. Inputs: team_ids = nested list 
    where each match contains teams, and each team is a 
    list of players. cheaters_data, list of lists, where 
    each sublist contains a cheater's unique account ID at index 0.
    Outputs: List with number of cheaters for each team. 
    Assumptions: Assumes nested data structure, will produce 
    incorrect results if structure is not met.
    """
    # Create set with cheater account IDs for faster lookup time.
    cheaters_set = {row[0] for row in cheaters_data}
    cheater_counts_lst = []
    
    for match in team_ids:

        for team in match:
            count = 0

            for player in team:
                if player[1] in cheaters_set: 
                    count += 1

            cheater_counts_lst.append(count)

    return cheater_counts_lst

def process_count_data(counts_list, should_print=True):
    """Processes and optionally prints the frequency of teams with specific 
    numbers of cheaters. Inputs: list of integers representing cheater counts.
    should_print = boolean to print results if True (default). Outputs: 
    returns a list with key values pairs (and prints output summary if 
    should_print=True). Assumes described format and 'frequency' 
    function from data_transformation module in the same host repository.
    """
    # Compute frequency for number of cheaters in teams. 
    overall_frequency = frequency(counts_list)

    if should_print:

        print("Expected counts from real data:")
        for i in range(5):
            print(f'Teams with {i} cheater(s): {overall_frequency.get(i, 0)}')
    
    count_freq_lst = [overall_frequency.get(i, 0) for i in range(5)]

    return count_freq_lst


# Implementation of all fucntionc below: Parts 2 & 3. 
def already_cheater(killing, earliest_kills_dict):
    """Determines if a killing occurred in a match where the first kill 
    was on or after midnight of the same day. Inputs: killing (list): 
    A list containing details of the killing [match_id, killer_id, 
    killed_id, kill_time], where kill_time is a datetime object. 
    earliest_kills_dict, maps match IDs to the earliest kill 
    time for each match. Outputs: bool, True if the earliest 
    kill in the match was on or after midnight of the kill day, 
    indicating whether a player is already considered a cheater. 
    False otherwise. Assumptions: Each killing is represented 
    as a list with the kill_time being a datetime object. 
    Assumes consistent structure of dataset. 
    """
    match_id = killing[0]
    kill_time = killing[3]

    # (1) Get midnight of kill_date.
    kill_date_midnight = kill_time.replace(hour=0, minute=0, second=0, microsecond=0)

    # (2) Check if earliest kill in this match is on or after midnight of the kill_date. 
    return earliest_kills_dict[match_id] >= kill_date_midnight


def is_active_cheater_by_day(kill, account_id, cheat_start_dict, earliest_kills_dict):
    """Determines if a player (`account_id`) was an active cheater 
    at the time of a kill. Inputs: kill (list) in format: [match_id, 
    killer_id, killed_id, kill_time], where kill_time is a datetime object.
    account_id (str), account ID of the player being assessed. cheat_start_dict 
    (dict), maps account IDs to their estimated cheating start date. 
    earliest_kills_dict (dict), maps match IDs to the earliest kill 
    time for each match. Returns: True if the player was an active 
    cheater during the kill, otherwise False. Assumes presence of clready_cheater
    function in the same data_analyses.py file, and consistent datastructures
    with dates in datetime format. 
    """
    kill_time = kill[3] 

    if account_id not in cheat_start_dict:
        return False

    cheat_start_date = cheat_start_dict[account_id].date()

    kill_date = kill_time.date()

    # If the day of the kill is before the day they started cheating, 
    # they are not a cheater yet. 
    if kill_date < cheat_start_date:
        return False

    elif kill_date > cheat_start_date:
        return True

    # If the kill_date == cheat_start_date, returns true if the first 
    # kill of the match happened after midnight of the kill_date.
    else:
        return already_cheater(kill, earliest_kills_dict)


def will_start_cheating_after_kill(kill, account_id, cheat_start_dict, earliest_kills_dict):
    """Determines if a player (`account_id`) is not cheating 
    yet at the time of a kill but will start cheating in the future.
    Inputs: kill (list), [match_id, killer_id, killed_id, kill_time], 
    where kill_time is a datetime object. account_id (str), the 
    account ID of the player being assessed. cheat_start_dict (dict), 
    maps account IDs to their estimated cheating start date (datetime object).
    earliest_kills_dict (dict), maps match IDs to the earliest kill time 
    (datetime object) for each match. Returns boolean with True if 
    `account_id` is in `cheat_start_dict`, and the kill time is:
    (A) Strictly before the day they start cheating, OR (B) On the same day, 
    but they are not considered a cheater yet for that match (cases where the
    first kill of the match happened before midnight, so they are not considered
    as cheaters yet). Returns false otherwise. Assumes consistent datastructure 
    and that all dates are in datetime format as well as presence of the 
    already_cheater function in the same data_analyses.py file. 
    """
    kill_time = kill[3]
    if account_id not in cheat_start_dict:
        return False

    cheat_start_date = cheat_start_dict[account_id].date()
    kill_date = kill_time.date()

    # If the day of the kill is before the day they started cheating, 
    # they become a cheater after the kill. 
    if kill_date < cheat_start_date:
        return True

    # If the day of the kill is after the day they started cheating, 
    # they were alrady a cheater and cannot become a cheater again. 
    elif kill_date > cheat_start_date:
        return False

    else:
        # kill_date == cheat_start_date => invert already_cheater
        # so that it returns True if they were not already a cheater. 
        return not already_cheater(kill, earliest_kills_dict)


def victims_became_cheaters(kills, earliest_kills_dict, cheat_start_dict, print_output=False):
    """Determines which players became cheaters after
    being killed by an active cheater. Input: kills, nested list 
    of kills with each sublist = [match_id, killer_id, killed_id, 
    kill_time]. cheaters, nested list where each sublist = 
    account_id, cheat_start_date, cheat_ban_date]. earliest_kills_dict 
    dictionary that maps match IDs to the earliest kill time 
    (datetime object) for each match. cheat_start_dict, maps account 
    IDs of cheaters to their cheat start date. print_output = boolean 
    prints summary if True; default is False. Output: List of unique 
    account IDs for players who started cheating after being killed by an 
    active cheater. Assumes other functions of this module as well as 
    the data_transformation module, and that all dates are in datetime format.
    Assumes victim becomes a cheater if: Player B has started cheating but 
    player A is not cheating. Player B kills player A. Player A starts cheating
    after that. 
    """
    # Using a set ensures that players who get killed by a cheater 
    # on more than one occasion before becoming a cheater themselves 
    # are only counted once. 
    vict_became_cheat_set = set()

    for match_id, killer_id, killed_id, kill_time in kills:

        # (1) Was the killer already a cheater at kill_time?
        if is_active_cheater_by_day([match_id, killer_id, killed_id, kill_time], 
                                    killer_id, cheat_start_dict, earliest_kills_dict):

            # (2) Does the victim become a cheater after this kill?
            # This also excludes cases where a cheater was killed by another active cheater.
            if will_start_cheating_after_kill([match_id, killer_id, killed_id, kill_time], 
                                              killed_id, cheat_start_dict, earliest_kills_dict):
                vict_became_cheat_set.add(killed_id)

    if print_output:
        print("In the given data,", len(vict_became_cheat_set),
              "players got killed by an active cheater on \nat least one occasion and then started cheating.")
    
    return list(vict_became_cheat_set)


def observers_became_cheaters(kills, cheat_start_dict, earliest_kills_dict, print_output=False):
    """Identifies players who observed an active cheater (who 
    killed at least three others before they themselves died) 
    and then started cheating. Inputs: kills, nested list where 
    each sublist is [match_id, killer_id, killed_id, kill_time]. 
    cheat_start_dict, dict mapping cheater account IDs to their 
    estimated cheating start date. earliest_kills_dict, dict 
    mapping match IDs to the earliest kill time for that match.
    print_output: optional boolean; if True prints a summary of 
    results. Default is False. Output: list of unique account IDs 
    for observers who later became cheaters. Assumes all dates are 
    objects in datetime format. Assumes observer becomes a cheater if:
    Player B has started cheating but player A is not cheating. Player
    B kills at least 3 other players before player A gets killed in 
    the game. At some point afterwards, player A starts cheating. 
    """
    # (1) Initiate an obs_became_cheat_set.
    obs_became_cheat_set = set()
    
    # (2) Create dict mapping match IDs to a list of the kills that happened in this match.
    kills_by_match_dict = group_by(kills, 0, return_dict=True)

    # (3) For each match id, sort kills by kill time.
    for match_id, match_kills in kills_by_match_dict.items():
        match_kills.sort(key=lambda k: k[3])
        
        # (4) Start a cheater_kills_count dict
        cheater_kills_count = {}

        # (5) Iterate over kills in chronological order.
        for kill in match_kills:
            killer_id = kill[1]
            killed_id = kill[2]
            kill_time = kill[3]

            # (6) Is the killer a cheater? 
            if is_active_cheater_by_day(kill, killer_id, cheat_start_dict, earliest_kills_dict):

                # (7) If yes, add to dictionary & update count. 
                cheater_kills_count[killer_id] = cheater_kills_count.get(killer_id, 0) + 1

            # (8) Are there any cheaters with 3 or more kills in the dictionary?
            if any(count >= 3 for count in cheater_kills_count.values()):

                # (9) Will the killed become a cheater after this kill?
                # This also returns false if they were already a cheater at current kill_time. 
                if will_start_cheating_after_kill(kill, killed_id, cheat_start_dict, earliest_kills_dict):

                    # (10) If yes, the killed is an observer who became a cheater. 
                    obs_became_cheat_set.add(killed_id)

    if print_output:
        print("In the given data,", len(obs_became_cheat_set),
              "players observed an active cheater on at least one occasion and then started cheating.")
        
    return list(obs_became_cheat_set)