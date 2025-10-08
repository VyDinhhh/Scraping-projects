
"""
The program extract information of SJSU faculties from
website and print it to a csv file

"""

import urllib.request
import urllib.error
import bs4
import re
import sys
import os




def read_url(url):

    try:
        with urllib.request.urlopen(url) as url_file:
            url_bytes = url_file.read()
            # decode bytes to string
            html_content = url_bytes.decode('utf-8')
            redirected_url = url_file.geturl()

            if "/people/" not in redirected_url:
                # Handle case https://www.sjsu.edu/brook/
                return None
            elif "This page is no longer available" in html_content:
                # Handle error page with message
                # "This page is no longer available"
                print(f"Error page encountered at URL: {url}")
            else:
                soup = bs4.BeautifulSoup(url_bytes, 'html.parser')
                return soup
    except urllib.error.URLError as url_err:
        print(f'Error opening url: {url}\n{url_err}')
    except Exception as other_err: # safer on the web
        print(f'Other error with url: {url}\n{other_err}')
    return None


def get_people_links(url):

    # Enter your code below and remove the pass statement
    soup = read_url(url)
    anchor_tags = soup('a')

    base = 'https://sjsu.edu/'
    if soup is not None:
        # generate the people links by filtering if the href starts with
        # /people/ or not then join it with base using urllib.parse.urljoin()
        people_list = [urllib.parse.urljoin(base, anchor.get('href', None))
                       for anchor in anchor_tags
                       if anchor.get('href', None).startswith('/people/')]

        # Notice that there is the link 'https://sjsu.edu/people/'
        # which is not needed, located at location 0 of the list
        return people_list[1:]


def extract_name(soup):

    if soup is not None:
        h1_tag = soup('h1')

        # Case: the page is accessible but has different format where h1 is
        # supposed to be the name => it leads to h1_tag.length == 0
        if len(h1_tag) > 0:

            full_name = h1_tag[0].get_text().strip()

            if ',' in full_name:
                # Find the comma to separate first name and last name
                number_of_commas = full_name.count(',')

                if number_of_commas < 2:
                    # Case 1 comma: separate first and last name
                    comma_index = full_name.index(',')
                    last_name, first_name = full_name[:comma_index],\
                                            full_name[comma_index + 2:]
                else:
                    # Case 2 commas: Solve the case when there are 2 commas
                    name_list = full_name.split()
                    last_name = name_list[0].strip(',')
                    first_name = name_list[1].strip(',')

            else:
                # Case 3: parse name when names have more than 2 words
                name_list = full_name.split()

                first_name = name_list[0]
                last_name = name_list[-1]

            return f'{last_name.strip()},{first_name.strip()}'
        else:
            return None



def extract_email(soup):


    regex = \
        re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9._%+-]+\.[A-Z|a-z]{2,}\b')

    email_anchor = soup.find(string=regex)

    return email_anchor.strip() if email_anchor is not None else ''


def extract_phone(soup):


    # return phone_anchor if phone_anchor is not None else None
    # Fine the tag h3 with text as Telephone
    phone_tag = soup.find(string='Telephone')
    # phone pattern to match phone number
    phone_pattern = r'(\(?[0-9]\)?){3}\s?-?\.?\/?([0-9]{3})\s?-?\s?\.?([' \
                    r'0-9]{4})'

    if phone_tag is not None:
        # find the next information which is phone number
        next_element = phone_tag.find_next()
        phone_number = re.search(phone_pattern, next_element.get_text())

        return '' if phone_number is None else phone_number.group().strip()

    else:
        return ''



def extract_education(soup):

    # Enter your code below and remove the pass statement
    h2 = soup.find('h2', string='Education')

    if h2 is not None:
        next_element = h2.find_next()
        tag = next_element.name
        # check type of tag
        if next_element is not None:
            if tag == 'p':
                education = \
                    next_element\
                    .get_text(separator=' ', strip=True)\
                    .replace(',', '-')\
                    .replace('\n', ' ').strip()
                return education
            # tag is ul, get the first next li
            elif tag == 'ul':
                education = \
                    next_element.find_next('li')\
                    .get_text(separator=' ', strip=True)\
                    .replace(',', '-')\
                    .replace('\n', ' ')
                return education

            else:
                return next_element\
                    .get_text(separator=' ', strip=True)\
                    .replace(',', '-')\
                    .replace('\n', ' ')

    else:
        return ''


def get_info(url):

    # Enter your code below and remove the pass statement
    # 1.  Call read_url to get the soup object
    soup = read_url(url)

    # 2.  Call extract_name, extract_email, extract_phone, and
    #     extract_education to get the relevant information
    if soup is not None:
        name = extract_name(soup)
        if name is None:
            return None
        else:
            email = extract_email(soup)
            phone = extract_phone(soup)
            education = extract_education(soup)

    # 3.  Combine the info in one comma seperated string and return it.
        return f'{name},{email},{phone},{education}'
    else:
        return None



def harvest(url, filename):


    # 1.  Call get_people_links to get the relevant links from the url
    people_links = get_people_links(url)

    # 2.  Open the file with a context manager
    # 3.  Write the column headers to the file
    column_headers = ["Last Name", "First Name", "Email", "Phone Number",
                     "Education"]
    with open(filename, "w", encoding='utf-8') as file:
        file.write(','.join(column_headers) + '\n')

        # 4.  Iterate over the links and call get_info on each one.
        # 5.  Write that information in the file
        for link in people_links:
            if get_info(link) is not None:
                file.write(get_info(link) + '\n')



def main():
    # Check the command line argument then call the harvest function
    arguments = sys.argv

    # if sys.argv list length is not 2 => Print error
    # if sys.argv[1] does not end with 'csv' => Print error
    if len(arguments) != 2:
        print('Error: Invalid number of arguments')
        print('Usage: scrape.py filename')
    elif not arguments[1].endswith('csv'):
        print('Please specify a csv filename')
    else:
        # Call harvest()
        harvest("https://sjsu.edu/people/", arguments[1])

if __name__ == '__main__':
    main()