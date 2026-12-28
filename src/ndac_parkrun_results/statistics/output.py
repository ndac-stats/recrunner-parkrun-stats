"""Common functions to support statistic outputs"""


def print_header(title: str) -> None:
    """Print a banner around the title

    Args:
        title (str): The title to appear in the header.
    """
    title_buffer = 6
    border_len = len(title) + title_buffer * 2
    header = f"""+{"-" * border_len}+
|{" " * title_buffer}{title.upper()}{" " * title_buffer}|
+{"-" * border_len}+"""

    print(header)


def print_sub_header(subtitle: str) -> None:
    """Print an underline under the subtitle

    Args:
        subtitle (str): The subtitle to appear above the underline.
    """
    subtitle_buffer = 6
    border_len = len(subtitle) + subtitle_buffer * 2
    subtitle = f"""{" " * subtitle_buffer}{subtitle.title()}{" " * subtitle_buffer}
{"-" * border_len}"""
    print(subtitle)


def print_horizontal_rule(length: int = 20) -> None:
    """Print a horizontal line of dashes

    Args:
        length (int, optional): Length of line. Defaults to 20.
    """
    print("-" * length)


if __name__ == "__main__":
    print_header("Statistics")
    print_sub_header("All time")
    print_horizontal_rule()
