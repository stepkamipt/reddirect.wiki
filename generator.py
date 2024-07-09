import os
from os import listdir
from os.path import isfile, isdir, join, basename, exists, splitext
import shutil
import urllib.parse


SidebarFileName = '_Sidebar.md'

# get markdown files in folder
def get_markdown_files(folder, exclude_folders=False):
	files = [f for f in os.listdir(folder)]
	files = [f for f in files if f.endswith('.md')]
	if exclude_folders:
		files = [f for f in files if f != basename(folder) + '.md']
	files = [f for f in files if f != SidebarFileName]
	files = [join(folder, f) for f in files]

	return files

# get all folders contains markdown
def get_markdown_folders_tree(folder):
	# get all subfolders
	folders = [f for f in listdir(folder)]
	folders = [join(folder, f) for f in folders if not f.startswith('.')]
	folders = [f for f in folders if isdir(f)]
	# get markdown subfolsders
	md_folders = []
	for subfolder in folders:
		subfolder_markdown =  get_markdown_folders_tree(subfolder)
		if subfolder_markdown:
			md_folders.append(subfolder_markdown)
	
	# get markdown files
	md_files = get_markdown_files(folder)
	
	if len(md_folders) + len(md_files) > 0:
		return (folder, md_folders)

	return None


# add markdown stub files to folders 
# (same-named file inside each folder
# contains markup) or move it (in tfs wiki
# such files exists on the same level as folders).
def setup_markup_folder_files(markup_folders_tree, markup_name=None):
	folder, subfolders = markup_folders_tree
	
	# process child folders
	for f in subfolders:
		setup_markup_folder_files(f)

	# folder markup file name
	folder_markup_path = markup_name if markup_name is not None else basename(folder) + '.md'
	folder_markup_path = join(folder, folder_markup_path)

	# process folder
	if not os.path.exists(folder_markup_path):
		tfs_wiki_markup_path = folder + '.md'
		if exists(tfs_wiki_markup_path):
			shutil.move(tfs_wiki_markup_path, folder_markup_path)
			print(f'move {tfs_wiki_markup_path} to {folder_markup_path}')
		else:
			with open(folder_markup_path, 'w') as file:
				print(f'stub .md file {folder_markup_path} created')
	else:
		print(f'{folder_markup_path} exists')

# get sidebar item name by file name
def get_sidebar_item_name(file_name):
	name =  basename(file_name)
	name, _ = os.path.splitext(name)
	name = name.replace('-', ' ')
	name = urllib.parse.unquote(name)
	return name



# get sidebar text for list of files
def get_files_sidebar(files, nesting):
	sidebar = ''
	for f in files:
		file_name = basename(f)
		file_name, _ = splitext(file_name)
		item_name = get_sidebar_item_name(f)
		sidebar += nesting * '  '
		sidebar += f'* [{item_name}](./{file_name})\n'
	return sidebar

# get sidebar text for list of folders
def get_folders_sidebar(files, nesting):
	sidebar = ''
	for f in files:
		file_name = basename(f)
		item_name = get_sidebar_item_name(f)
		sidebar += nesting * '  '
		sidebar += f'* [{item_name}](./{file_name})\n'
	return sidebar




# add sidebar to folder tree
def add_sidebar_to_folder(markup_folders_tree, top_sidebar='', bottom_sidebar='', nesting=0):
	folder, subfolders = markup_folders_tree
	md_files = get_markdown_files(folder, True)
	md_files_sidebar = get_files_sidebar(md_files, nesting)
	subfolders_sidebar = get_folders_sidebar([f for f, _ in subfolders], nesting)

	for i, subfolder in enumerate(subfolders):
		current_top_sidebar = top_sidebar
		current_top_sidebar += get_folders_sidebar([f for f, _ in subfolders[:i+1]], nesting)

		current_bottom_sidebar = get_folders_sidebar([f for f, _ in subfolders[i+1:]], nesting)
		current_bottom_sidebar += md_files_sidebar
		current_bottom_sidebar += bottom_sidebar
		add_sidebar_to_folder(subfolder, current_top_sidebar, current_bottom_sidebar, nesting + 1)

	sidebar_path = join(folder, SidebarFileName)
	print(f'creating sidebar {sidebar_path}')
	with open(sidebar_path, 'w', encoding='utf-8') as file:
		file.write(top_sidebar + subfolders_sidebar + md_files_sidebar + bottom_sidebar)







'''# has markdown inside folder
def has_markdown(folder):
    for root, dirs, files in os.walk(folder):
        for file in files:
            if file.endswith('.md'):
            	return True
    return False

# get .md file sidebar description
def get_sidebar_item(markdown_file):
	file_name =  os.path.basename(markdown_file)
	file_name, _ = os.path.splitext(file_name)
	item_name = file_name.replace('-', ' ')
	item_name = urllib.parse.unquote(item_name)
	return f'* [{item_name}](./{file_name})\n'

# get subfolders inside folder
def get_subfolderS(folder):
	subfolders = []
	for f in os.listdir(folder):
		if f.startswith('.'):
			continue
		f = os.path.join(folder, f)
		if os.path.isdir(f):
			subfolders.append(f)
	return subfolders

# get markdown files inside folder
def get_markdown_files(folder):
	markdown_files = []
	for f in os.listdir(folder):
		if not f.endswith('.md'):
			continue
		f = os.path.join(folder, f)
		if not os.path.exists(f[:-3]):
			markdown_files.append(f)
	return markdown_files

def offset(text, level):
	if not text:
		return text
	return = '\n'.join('  ' * level + line for line in text.splitlines())


def process_folder(folder, nesting_level=0, up_sidebar='', down_sidebar=''):
	# processing for top level
	if not has_markdown(folder):
		return ''
	folder_stub_markdown = folder + '.md'
	if nesting_level > 0 and not os.path.exists(folder_stub_markdown):
		with open(folder_stub_markdown, 'w') as file:
			print(f'stub .md file {folder_stub_markdown} created')
	sidebar = get_sidebar_item(folder_stub_markdown)

	# process markdown items
	markdown_items_sidebar = offset('\n'.join([get_sidebar_item(f)) for f in get_markdown_files(folder)
	for f in get_markdown_files(folder):
		markdown_items_sidebar += get_sidebar_item(f)

	# process subfolders
	subfolders_sidebar = ''
	subfolders = get_subfolderS(folder)
	for i, f in enumerate(subfolders):
		subfolders_sidebar += process_folder(f, nesting_level + 1)
		current_up_sidebar = offset('\n'.join([get_sidebar_item(s) for s in subfolders[:i]]), level)
		current_down_sidebar = offset('\n'.join([get_sidebar_item(s) for s in subfolders[i+1:]]), level)
		current_down_sidebar
		down_sidebar += markdown_items_sidebar

	return sidebar'''


if __name__ == '__main__':
	markdown_folders_tree = get_markdown_folders_tree('.') 
	print(markdown_folders_tree)
	setup_markup_folder_files(markdown_folders_tree, 'Home.md')
	add_sidebar_to_folder(markdown_folders_tree)