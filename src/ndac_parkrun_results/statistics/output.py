"""Common functions to support statistic outputs"""

def print_header(title: str) -> None:
    """Print a banner around the title

    Args:
        title (str): The title to appear in the header.
    """
    title_buffer = 6
    border_len = len(title) + title_buffer * 2
    header = \
f"""+{"-"*border_len}+
|{" "*title_buffer}{title.upper()}{" "*title_buffer}|
+{"-"*border_len}+"""

    print(header)

if __name__ == "__main__":
    title = "Statistics"
    print_header(title)