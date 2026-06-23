#!/usr/bin/python

# Copyright: (c) 2018, Terry Jones <terry.jones@example.org>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: my_test

short_description: This is my test module

# If this is part of a collection, you need to use semantic versioning,
# i.e. the version is of form "2.5.0" and not "2.4"
version_added: "1.0.0"

description: This is my longer description explaining my test module.

options:
    name:
        description: This is the message to send to the test module.
        required: true
        type: str
    new:
        description:
            - Control to demo if the request of this module is changed or not.
            - Parameter description can be a list as well.
        required: false
        type: bool
# Specify this value according to your collection
# in format of namespace.collection.doc_fragment_name
extends_documentation_fragment:
    - my_namespace.my_collection.my_doc_fragment_name

author:
    - Your name (@yourGithubHandle)
'''

EXAMPLES = r'''
# Pass in a message
- name: Test with a message
  my_namespace.my_collection.my_test:
    name: hello world

# pass in a message and have changed true
- name: Test with a message and changed output
  my_namespace.my_collection.my_test:
    name: hello world
    new: true

# fail the module
- name: Test failure of the module
  my_namespace.my_collection.my_test:
    name: fail me
'''

RETURN = r'''
# These are examples of possible return values, and in general should use other names for return values.
original_message:
    description: The original name param that was passed in.
    type: str
    returned: always
    sample: 'hello world'
message:
    description: The output message that the test module generates.
    type: str
    returned: always
    sample: 'goodbye'
'''


import hashlib
import os
from pathlib import Path
from ansible.module_utils.basic import AnsibleModule

def calculate_sha256(file_path):
    with open(file_path, "rb") as file:
        content = file.read()
    return hashlib.sha256(content).hexdigest()

def create_file(path, name, content):
    path_to_file = Path(path) / name
    result = {"changed": False, "message": ""}
    Path(path).mkdir(parents=True, exist_ok=True)
    
    # If file exists, check if content changed
    if path_to_file.exists():
        old_digest = calculate_sha256(path_to_file)    
        tmp_dir = Path.home() / 'tmp'
        tmp_dir.mkdir(parents=True, exist_ok=True)
        tmp_path = tmp_dir / name
        
        with open(tmp_path, 'w') as f:
            f.write(content)
        
        new_digest = calculate_sha256(tmp_path)
        os.remove(tmp_path)
        
        if old_digest != new_digest:
            with open(path_to_file, 'w') as f:
                f.write(content)
            result["changed"] = True
            result["message"] = "File updated"
        else:
            result["message"] = "File unchanged"
    else:
        # File doesn't exist, create it
        with open(path_to_file, 'w') as f:
            f.write(content)
        result["changed"] = True
        result["message"] = "File created"
    
    return result

def remove_file(path, name):
    path_to_file = Path(path) / name
    result = {"changed": False, "message": ""}
    
    if path_to_file.exists():
        os.remove(path_to_file)
        result["changed"] = True
        result["message"] = "File removed"
    else:
        result["message"] = "File does not exist"
    
    return result

def main():
    module_args = dict(
        name=dict(type='str', required=True),
        path=dict(type='str', required=True),
        content=dict(type='str', required=True),
        state=dict(type='str', required=True, choices=['present', 'absent'])
    )

    result = dict(
        changed=False,
        original_message='',
        message=''
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True
    )

    name = module.params['name']
    path = module.params['path']
    content = module.params['content']
    state = module.params['state']

    result['original_message'] = {
        'name': name,
        'path': path,
        'state': state
    }

    # Check mode
    if module.check_mode:
        result['message'] = f"Would {'create' if state == 'present' else 'remove'} file {name} at {path}"
        module.exit_json(**result)

    try:
        if state == 'present':
            file_result = create_file(path, name, content)
            result['changed'] = file_result['changed']
            result['message'] = file_result['message']
        elif state == 'absent':
            file_result = remove_file(path, name)
            result['changed'] = file_result['changed']
            result['message'] = file_result['message']
        
        module.exit_json(**result)
    
    except Exception as e:
        module.fail_json(msg=f"Error: {str(e)}", **result)

if __name__ == '__main__':
    main()