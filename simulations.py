
# Import required modules. 
import random
from copy import deepcopy 
from data_transformations import *
from data_analyses import *


# The three functions below: (1) extract the relevant data, (2) shuffle it, (3) append it back.
def extract_elements_nested(data, index):
    """Extracts elements from a specific index in nested lists.
    Inputs: data, nested list of lists, where each sublist represents 
    a collection of data. index, integer, the index of the element 
    to extract from each sublist. Output: a flat list containing the 
    elements extracted from the specified index of each sublist.
    Assumes nested list with consistent structure. 
    """
    extracted_elements_lst = [sublist[index] for game in data for sublist in game]

    return extracted_elements_lst


def shuffle(data):
    """Returns a shuffled version of the input list without 
    modifying the original. Inputs: data, the list to be shuffled.
    Returns: new list with the elements of the original list shuffled.
    Assumes list inout strucutre and random.sample function from random 
    module. 
    """

    shuffled_lst = random.sample(data, len(data))

    return shuffled_lst


def assign_back(data, shuffled_ids, element_index):
    """Assigns shuffled IDs back to a nested list at a specified
    index without altering the original structure. Input: data, 
    a nested list containing sublists of any structure. shuffled_ids, 
    list of elements to insert into each innermost sublist. element_index, 
    index within each innermost sublist to replace with a shuffled ID.
    Returns new nested list (data_copy_lst) with the updated values is returned.
    Assumes data has consistent nested structure and length of shuffled_ids 
    matches number of innermost sublists in data. Does not overwrite the
    input list. 
    """
    # Work on a copy to avoid modifying the original.
    data_copy_lst = deepcopy(data)  

    # Create an iterator for shuffled IDs. 
    id_iter = iter(shuffled_ids)  
    
    for game in data_copy_lst:
        for sublist in game:
            sublist[element_index] = next(id_iter)
    
    return data_copy_lst


# Merges the three functions above. 
def extract_shuffle_reassign(list_to_shuffle, shuffle_index):
    """Randomly shuffles elements at a given index within 
    the innermost lists of a triple-nested list. Inputs: 
    list_to_shuffle, Triple-nested list ([[[]]]). shuffle_index: 
    Index of elements within innermost lists to shuffle. Returns:
    New triple-nested list with shuffled elements at the specified index.
    Assumes presence of other functions in this module and consistent
    structure of list_to_shuffle. 
    """
    # (a) Extract element to be shuffled. 
    elements_to_shuffle = extract_elements_nested(list_to_shuffle, shuffle_index)
    
    # (b) Shuffle list of extracted elements.
    shuffled_elements = shuffle(elements_to_shuffle)
    
    # (c) Assign elements back without modifying initial structure. 
    shuffled_lst = assign_back(list_to_shuffle, shuffled_elements, shuffle_index)

    return shuffled_lst


# Compute simulations for Part 1. 
def cheaters_team_up_simulation(data, cheaters, repeat_number, should_print=True):
    """Simulates cheater team-ups by randomly shuffling the team IDs
    among the players of a match and prints mean and 95% CIs by number of 
    players in a team across simulations. Inputs: data, nested list where
    each sublist contains information on team IDs, with the structure
    [match_id, player_id, team_id]. cheaters, nested list on cheaters, 
    where each sublist has player_id at index [0]. repeat_number, number 
    of simulation iterations. should_print, if True (default) prints 
    a summary of the results. Returns: list[tuple[float, float, float]]: 
    A list of 5 tuples, where each tuple contains the mean and 95% CIs 
    for the number of teams with 0, 1, 2, 3, or 4 cheaters if should_print=
    False, print statement with summary is True. Assumes repeat_number is 
    a positive integer, and helper functions from data transformation and 
    analyses modules. 
    """
    # (1) Initialise empty list that will hold the number of cheaters on the same team.
    summary_cheat_same_team_lst = []

    for _ in range(repeat_number):
        # (2) Group team_ids by match_id (sublist index = 0).
        matches = group_by(data, 0)
        
        # (3) Randomly shuffle team_id's (sublist index = 2) among players in a match.
        shuffled_matches_lst = extract_shuffle_reassign(matches, 2)
        
        # (4) Within each match, group_by team_id.
        teams = [group_by(match, 2) for match in shuffled_matches_lst]
        
        # (5) Within each team, count the frequency of cheaters.
        cheater_counts_lst = count_cheaters(teams, cheaters)

        # (6) Process data to return cheater frequency by team. 
        cheater_frequency_lst = process_count_data(cheater_counts_lst, should_print=False)

        # (7) Append list with cheater frequency for this simulation to summary list. 
        summary_cheat_same_team_lst.append(cheater_frequency_lst)

    # (8) Reformat to 5 lists with cheater frequency by team (0-4) instead of sublists per simulation. 
    transposed_cheater_freq = list(map(list, zip(*summary_cheat_same_team_lst)))
    
    # (9) Compute mean and CIs for the number of teams that have 0, 1, 2, 3 or 4 cheaters.
    list_of_tuples_results = [mean_ci(sublist) for sublist in transposed_cheater_freq]

    # (10) Print results. 
    if should_print:
        print("\nSummary of expected counts after", repeat_number, 
              "simulations where team IDs were randomly shuffled in a match:\n" +
              "\n".join([f"Teams with {i} cheater(s): Mean = {mean_value:.2f}, 95% CIs = ({lower_ci:.2f}, {upper_ci:.2f})"
                         for i, (mean_value, lower_ci, upper_ci) in enumerate(list_of_tuples_results)]))

    else:
        return list_of_tuples_results


# For parts 2 & 3, a restricted shuffle was implemented that randomises within a game 
# and keeps the timing and structure of interactions. But it is not a 'naive' shuffle
# where all killer IDs and killed IDs are respectively randomly shuffled within a match. 
# For example, when naively shuffling killer IDs, a cheater's new killer ID might have a cheat 
# start time that does not match the kill time anymore. This can lead to an unintented 
# significant reduction in the number of kills by active cheaters. The function below
# implements a slightly restricted shuffle to prevent this. 
def restricted_shuffle_by_match(kills_grouped, cheat_start_dict):
    """Shuffle the killer IDs in each match such that: 
    (A) If the original killer was an 'ever cheater', pick a random new killer 
    who is also an 'ever cheater' in this match. (B) If the original killer 
    never cheated, pick from the 'never cheated' group. kills_grouped,
    list of sublists (one per match), where each sublist contains kill 
    events structured as [match_id, killer_id, victim_id, kill_time].
    (This is the output of `group_by(kills, 0)`). cheat_start_dict, 
    dictionary mapping player account IDs to their estimated cheating 
    start dates. Returns: a flattened list of shuffled kill events, where 
    each event is structured as [match_id, new_killer_id, victim_id, kill_time]. 
    Note. If no eligible replacements exist for a killer, the original killer 
    ID is retained.
    """

    shuffled_all_lst = []

    for match_kills in kills_grouped:
        if not match_kills:
            continue

        # (1) Extract killers and victims in this match.
        match_players = set()
        for row in match_kills:

            # row = [match_id, killer_id, victim_id, kill_time].
            match_players.add(row[1])  # killer
            match_players.add(row[2])  # victim
        match_players = list(match_players)

        # (2) Separate these players into "ever cheated" vs "never cheated".
        cheater_players = [p for p in match_players if p in cheat_start_dict]
        non_cheater_players = [p for p in match_players if p not in cheat_start_dict]

        new_events = []
        for row in match_kills:
            match_id, old_killer, victim, kill_time = row

            # (3) Check if old_killer is a known cheater.
            if old_killer in cheat_start_dict:

                # Eligible killers are from cheater_players.
                eligible_killers = cheater_players
            else:

                # Eligible killers are from non_cheater_players.
                eligible_killers = non_cheater_players

            # If no one else is eligible, fallback.
            if not eligible_killers:
                new_killer = old_killer
            else:
                new_killer = random.choice(eligible_killers)

            # (4) Construct the new row.
            new_events.append([match_id, new_killer, victim, kill_time])

        shuffled_all_lst.extend(new_events)

    return shuffled_all_lst


# Implementation: Parts 2 & 3, simultaneously computes the randomisations and 
# expected counts required for both parts.
def start_cheating_simulation(kills, cheaters, earliest_kills_dict, cheat_start_dict, repeat_number):
    """Simulates multiple iterations to estimate the frequency of 
    both victims and observers of cheaters who become cheaters themselves.
    Inputs: kills, nested list of kill events with each sublist in 
    the format: ['match_id', 'account_id_killer', 'account_id_killed_player', 
    'kill_time']. cheaters, nested list where each sublist = account_id, 
    cheat_start_date, cheat_ban_date]. earliest_kills_dict, mapping of players
    to their earliest kill times. cheat_start_dict = dictionary mapping player 
    account IDs to their estimated cheating start dates. repeat_number, integer 
    specifying the number of simulation iterations. Outputs: Tuple containing, 
    (1) victims_mean_cis: summary of victims becoming cheaters across simulations. 
    (2) observers_mean_cis: summary of observers becoming cheaters across simulations. 
    Assumptions: data in described format. Presence of functions in data_transformations
    and data_analyses modules in host repository. 
    """
    # (1) Initialise empty lists to hold the number of players who became cheaters for each simulation.
    vict_became_cheat_lst = []
    obs_became_cheat_lst = []

    for _ in range (repeat_number):
        # (2) Group the data by match_id.
        kills_by_match_lst = group_by(kills, 0)

        # (3) Doing a restricted shuffle by match to preserve the timing and structure of interactions. 
        shuffled_kills_lst = restricted_shuffle_by_match(kills_by_match_lst, cheat_start_dict)

        # (Vic.1) Compute expected counts of victims of cheating who started cheating for iteration.
        vic_became_cheaters = victims_became_cheaters(shuffled_kills_lst, earliest_kills_dict, cheat_start_dict)

        # (Vic.2) Append result to victims_became_cheaters list.
        vict_became_cheat_lst.append(len(vic_became_cheaters))

        # (Obs.1) Compute expected counts for observers of cheating who started cheating for iteration.
        obs_became_cheaters = observers_became_cheaters(shuffled_kills_lst, cheat_start_dict, earliest_kills_dict)

        # (Obs.2) Append result to observers_became_cheaters. 
        obs_became_cheat_lst.append(len(obs_became_cheaters))
    
    # (Vic.3) Compute the mean and CI of victims of cheating across all simulations. 
    victims_mean_cis = mean_ci(vict_became_cheat_lst)

    # (Obs.3) Compute the mean and CI of observers of cheating across all simulations.
    observers_mean_cis = mean_ci(obs_became_cheat_lst)

    return victims_mean_cis, observers_mean_cis


# Print findings from simulations in Parts 2 & 3. 
def print_simulation_results(simulation_results, result_type):
    """Prints simulation results for victims or observes of cheating who 
    started cheating. Inputs: simulation_results, tuple of two summaries 
    (mean, lower_ci, upper_ci) returned by start_cheating_simulation, one 
    for victims and one for observers. result_type: String indicating which 
    summary to print; must be either 'victims' or 'observers'. Prints 
    formatted results to the console. Print statements assume that the
    number of simulations is 20. 
    """
    victims_summary, observers_summary = simulation_results

    print("\nAfter 20 simulations where player IDs were shuffled within a game,")

    if result_type == 'victims':
        mean, lower_ci, upper_ci = victims_summary
        print(f"""the mean number of players who got killed by a cheater on at least 
one occasion and then started cheating is: {mean:.2f}, 
with a 95% confidence interval from {lower_ci:.2f} to {upper_ci:.2f}.""")
        
    elif result_type == 'observers':
        mean, lower_ci, upper_ci = observers_summary
        print(f"""the mean number of players who observed an active cheater on at least 
one occasion and then started cheating is: {mean:.2f}, 
with a 95% confidence interval from {lower_ci:.2f} to {upper_ci:.2f}.""")
              
    else:
        raise ValueError("result_type must be either 'victims' or 'observers'.")