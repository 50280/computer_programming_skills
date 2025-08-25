
# Import required modules:
from datetime import datetime
import csv


# Data type conversion functions; can be adapted to future needs. 
def to_int(value): 
    """Converts the given input value to integer format.
    Input: value of any type that can be converted to an int. 
    Output: int represenation of input. Note. If the input is
    float, it will be truncated (not rounded) to its integer value."""
    return int(value)

def to_float(value): 
    """Converts the given input value to a floating-point number.
    Input: value of any type that can be converted to a float.
    Output: floating-point representation of the input value."""
    return float(value)

def to_string(value): 
    """Converts the given input value into a string format.
    Input: value of any type that can be converted to a string.
    Output: string representation of input value."""
    return str(value)

def to_list(value): 
    """Converts input value into a list by splitting it at 
    each comma. Input: A string that contains elements 
    separated by commas. Output: List of strings, where 
    each element is derived from splitting the input value by commas.
    Assumes input value is a string."""
    return value.split(',')

def to_dict(value): 
    """Converts the given input into a dictionary. 
    Input: data structure that can be converted into a dictionary.
    Output: dict object created from the input value.
    Assumes the input is in a format that can be directly 
    converted to a dictionary using Python's dict() function."""
    return dict(value)

def to_set(value): 
    """Converts the given input into a Python set, 
    ensuring unique and unordered elements. Input:
    An iterable containing elements to be converted into a set.
    Output: set containing the unique elements from the input value.
    Assumes input value is iterable."""
    return set(value)

def to_date(value, date_format='%Y-%m-%d %H:%M:%S.%f'):
    """Converts a string representation of a date into a 
    `datetime` object using the specified format. Inputs:
    value, string representation of the date to be converted.
    date_format, string specifying the date format to use for 
    conversion. Default is `'%Y-%m-%d %H:%M:%S.%f'` Returns:
    `datetime` object representing the parsed date and time.
    Assumes string matches specified date format."""
    return datetime.strptime(value, date_format)


# Create global variable: dictionary mapping datatypes to conversion functions. 
BASE_DATATYPE_CONVERSIONS = {
    'int': to_int,
    'float': to_float,
    'string': to_string,
    'list': to_list,
    'dict': to_dict,
    'set': to_set
}


# Read and process data in in one iteration. 
def process_file(fpath, datatypes_lst, date_format='%Y-%m-%d %H:%M:%S.%f', delimiter='\t', encoding='utf-8'):
    """Processes a structured text file by reading and converting 
    contents row by row in a single pass, based on specified data type. 
    Returns dataset as a list of converted rows. Inputs: fpath, string with 
    filepath to the dataset to be processed. datatypes_lst, list with expected 
    data type for each column in the dataset. Supported types include 
    'int', 'float', 'string', 'date', 'range', 'dict', 'set'. date_format, 
    optional - string used for converting date values 
    (default: '%Y-%m-%d %H:%M:%S.%f'). delimiter, str
    used to separate columns in the file, default: '\t'. encoding, 
    string with file's encoding format, default: 'utf-8'.
    Output: converted_data_lst, nested list where each element is a row 
    (list of values) with its data converted to the specified types. 
    Assumes csv module and data_transformations module have been loaded."""
    
    converted_data_lst = []

    # Open the file and process rows as they are read.
    with open(fpath, encoding=encoding, newline='') as f:
        reader = csv.reader(f, delimiter=delimiter)

        for row in reader:

            # Use list comprehension to convert each value in the row based on its datatype.
            converted_row = [
                to_date(value, date_format) if dtype == 'date' 
                else BASE_DATATYPE_CONVERSIONS[dtype](value)
                for value, dtype in zip(row, datatypes_lst)
            ]
            converted_data_lst.append(converted_row)

    return converted_data_lst


# Process multiple datasets at once.
def process_all_from_config(config):
    """Processes multiple datasets based on a configuration dictionary.
    Note that this function processes datasets in the order in which they
    are defined in the dataset configuration dictionary.
    Args: config (dict): A dictionary containing dataset configurations. 
    Each key is a dataset name, and its value is another dictionary with:
    (1) 'filepath': Path to the dataset file, (2)'datatypes_lst': List of 
    datatypes for each column, (3) 'date_format': Date format string for 
    date columns. Returns a tuple of processed datasets in the same order 
    as the keys appear in the config. Relies on process_file function 
    in the same host data_processing.py file. 
    """
    results = []

    for _, params in config.items():

        # Use the default date format if not specified.
        date_format = params.get('date_format', '%Y-%m-%d %H:%M:%S.%f')
        
        results.append(process_file(

            fpath=params['filepath'],
            datatypes_lst=params['datatypes_lst'],
            date_format=date_format

        ))
    
    return tuple(results)