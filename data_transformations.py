
def group_by(nested_list, group_key, return_dict=False): 
    """Groups elements of a nested list based on 
    a specified key and returns them as a list of lists.
    Input: nested_list = takes nested list; typically sublists 
    are rows of datasets. group_key = integer; index in 
    sublist used to group sublists. return_dict (bool): If True, 
    returns a dictionary. Default is False. Output: list or dict, 
    grouped data as a list of lists (default) or a dictionary if
    `return_dict` is True. Assumes all sublists have the same 
    length and index is always valid.
    """
    grouped_data_dict = {} 

    for sublist in nested_list: 
        key = sublist[group_key] 

        if key not in grouped_data_dict: 
            grouped_data_dict[key] = [] 

        grouped_data_dict[key].append(sublist) 

    if return_dict:
        return grouped_data_dict
    else:
        return list(grouped_data_dict.values())


def frequency(lst):
    """Takes a flat list and calculates frequency of its elements.
    Input: One list, not nested. Output: Returns a dictionary where 
    each key is a unique element in the list, and values are frequencies 
    of that element. Assumes all elements are hashable.
    """
    frequency_dict = {}

    for item in lst:

        if item in frequency_dict:
            frequency_dict[item] += 1
        else:
            frequency_dict[item] = 1

    return frequency_dict


# Implementation: Used to optimise the search for observers of cheating who started cheating.
# Neccessary for part 3, but also used in part 2 because this is where the counts for 
# observers of cheating who started cheating are computed implicitly in the simulation. 
def precompute_cheat_start(cheaters):
    """Creates a dictionary mapping player account IDs 
    to their estimated cheating start dates. Input:
    cheaters (nested list): Each sublist contains information 
    about a cheater:[player_account_id, cheat_start_date, ban_date]
    Returns: dictionary where keys are player account IDs and 
    values are the estimated cheating start dates.
    """
    cheat_start_dict = {cheater[0]: cheater[1] for cheater in cheaters}

    return cheat_start_dict


# Implemented in parts 2 & 3 to optimise search time 
# and check if a player was already a cheater.
def precompute_earliest_kills(kills):
    """Creates a dictionary with the earliest kill time for each unique 
    match_id. Input: Nested list where each list represents a kill event, 
    in format: [match_id, killer_id, killed_id, kill_time], where kill_time 
    is a datetime object. Output: Returns a dictionary where the keys are 
    match_ids and the values are the first kill in that match. Assumes 
    match_id is at index [0], and kill_time at index [3] for each
    sublist of the data. 
    """
    earliest_kills_dict = {}

    for kill in kills:
        match_id, kill_time = kill[0], kill[3]
        
        # Update the dictionary if the match_id is not present or kill_time is earlier.
        if match_id not in earliest_kills_dict or kill_time < earliest_kills_dict[match_id]:
            earliest_kills_dict[match_id] = kill_time

    return earliest_kills_dict