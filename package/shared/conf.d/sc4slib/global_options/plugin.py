#! /usr/bin/env python3

import os
import shutil
import jinja2

plugin_path = os.path.dirname(os.path.abspath(__file__))

templateLoader = jinja2.FileSystemLoader(searchpath=plugin_path)
templateEnv = jinja2.Environment(
    loader=templateLoader,
    autoescape=jinja2.select_autoescape(default_for_string=False),
)
tm = templateEnv.get_template("plugin.jinja")

default_vmware_groupmsg_max_lines = 32
try:
    vmware_groupmsg_max_lines = int(
        os.getenv(
            "SC4S_SOURCE_VMWARE_VSPHERE_GROUPMSG_MAX_LINES",
            str(default_vmware_groupmsg_max_lines),
        )
    )
except ValueError:
    vmware_groupmsg_max_lines = default_vmware_groupmsg_max_lines
if not 1 <= vmware_groupmsg_max_lines <= 2**31 - 1:
    vmware_groupmsg_max_lines = default_vmware_groupmsg_max_lines

msg = tm.render(
    stats_freq=os.getenv("SC4S_GLOBAL_OPTIONS_STATS_FREQ", 30),
    stats_level=os.getenv("SC4S_GLOBAL_OPTIONS_STATS_LEVEL", 1),
    log_fifo=os.getenv("SC4S_GLOBAL_OPTIONS_LOG_FIFO", 10000),
    vmware_groupmsg_max_lines=vmware_groupmsg_max_lines,
)

print(msg)
