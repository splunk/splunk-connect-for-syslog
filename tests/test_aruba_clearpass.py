# Copyright 2019 Splunk, Inc.
#
# Use of this source code is governed by a BSD-2-clause-style
# license that can be found in the LICENSE-BSD2 file or at
# https://opensource.org/licenses/BSD-2-Clause

import shortuuid

from jinja2 import Environment, select_autoescape

from .sendmessage import sendsingle
from .splunkutils import  splunk_single
from .timeutils import time_operations
import datetime

import pytest

env = Environment(autoescape=select_autoescape(default_for_string=False))

test_data_cppm = [
    "{{ mark }}{{ aruba_time }} {{ host }} CPPM_System_Events 973 1 0 event_source=SnmpService,level=ERROR,category=Trap,description=Switch IP=10.17.8.67. Ignore v2c trap. Bad    security name in   trap,action_key=Failed,timestamp=2014-06-03 13:05:30.023+05:30",
    "{{ mark }}{{ aruba_time }} {{ host }} TEST filter 0 1 0 Common.Alerts=WebAuthService: User 'bbb' not present in [Local User Repository](localhost)User 'bbb' not present in ClearPass Lab AD(adisam.arubapoc.local),Common.Alerts-Present=0,Common.Audit-Posture-Token=UNKNOWN,Common.Auth-Type=,Common.Enforcement-Profiles=[Deny Application Access Profile],Common.Error-Code=201,Common.Host-MAC-   Address=,Common.Login-Status=REJECT,Common.Monitor-Mode=Enabled,Common.Request-Id=W0000002e-01-533557ec,Common.Request-Timestamp=2014-03-  28 16:37:24.417+05:30,Common.Roles=,Common.Service=EAI ClearPass Identity Provider (SAML IdP Service),Common.Source=Application,Common.System-Posture-Token=UNKNOWN,Common.Username=bbb,WEBAUTH.Auth-Source=,WEBAUTH.Host-IP-  Address=127.0.0.1,",
    "{{ mark }}{{ aruba_time }} {{ host }} All Session Log Fields 4 1 0 Common.Alerts-Present=0,Common.Audit-Posture-Token=UNKNOWN,Common.Auth-Type=,Common.Enforcement-Profiles=EAI ClearPass Identity Provider (SAML IdP Service) Profile,Common.Error-Code=0,Common.Host-MAC-   Address=,Common.Login-Status=ACCEPT,Common.Monitor-Mode=Disabled,Common.Request-Id=W00000032-01-  5335874b,Common.Request-Timestamp=2014-03-  28 19:59:31.533+05:30,Common.Roles=[Employee], [User Authenticated],Common.Service=EAI ClearPass Identity Provider (SAML IdP Service),Common.Source=Application,Common.System-Posture-Token=UNKNOWN,Common.Username=prem1,WEBAUTH.Auth-Source=[Local User Repository],WEBAUTH.Host-IP-  Address=127.0.0.1,",
    "{{ mark }}{{ aruba_time }} {{ host }} All Events 710 1 0 Timestamp=Mar 28, 2014 19:59:39 IST,Source=Endpoint Context Server,Level=ERROR,Category=MaaS360: Communication Error,Action=Failed,Description=Failed to fetch Endpoint details from MaaS360 - verify Proxy settings, Server credentials and retry.",
    "{{ mark }}{{ aruba_time }} {{ host }} All Audits 30 1 0 Timestamp=Mar 28, 2014 16:46:59 IST,Source=All Audits,Category=Syslog Export Data,Action=MODIFY,User=admin",
]


@pytest.mark.addons("aruba")
@pytest.mark.parametrize("event", test_data_cppm)
def test_aruba_clearpass_cppm(
    record_property,  setup_splunk, setup_sc4s, get_host_key, event
):
    host = "aruba-cp-" + get_host_key

    dt = datetime.datetime.now(datetime.timezone.utc)
    _, bsd, _, date, _, _, epoch = time_operations(dt)

    aruba_time = dt.strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]
    epoch = epoch[:-3]

    mt = env.from_string(event + "\n")
    message = mt.render(
        mark="<46>", bsd=bsd, host=host, date=date, aruba_time=aruba_time
    )

    sendsingle(message, setup_sc4s[0], setup_sc4s[1][514])

    st = env.from_string(
        'search _time={{ epoch }} index=netops host="{{ host }}" sourcetype="aruba:clearpass"'
    )
    search = st.render(epoch=epoch, host=host)

    result_count, _ = splunk_single(setup_splunk, search)

    record_property("host", host)
    record_property("resultCount", result_count)
    record_property("message", message)

    assert result_count == 1


test_data_cppm_classes = [
    (
        "{{ mark }}{{ aruba_time }} {{ host }} CPPM_System_Events 1 1 0 event_source=SnmpService,level=ERROR,category=Trap,description=Switch IP=10.17.8.67. Ignore v2c trap. Bad    security name in   trap,action_key=Failed,timestamp=2014-06-03 13:05:30.023+05:30",
        "system-event",
    ),
    (
        "{{ mark }}{{ aruba_time }} {{ host }} CPPM_Alert 11315736 1 0 session_id=R,service_name=RADIUS,alert=MSCHAP: Authentication failed. will re-try based on config,timestamp=2024-01-04 11:37:53.649+01",
        "alert",
    ),
    (
        "{{ mark }}{{ aruba_time }} {{ host }} CPPM_Endpoint_Profile 1 1 0 mac_address=1,ip_address=1.1.1.1,static_ip=1.1.1.1,hostname=1,mac_vendor=Intel Corporate,device_category=Computer,device_family=Windows,device_name=Windows 10,fingerprint={},updated_at=2024-01-04 11:39:51.602362+01,added_at=2023-12-11 11:20:42.876235+01",
        "endpoint-profile"
    ),
    (
        "{{ mark }}{{ aruba_time }} {{ host }} CPPM_Policy_Server_Session 1 1 0 session_id=1,monitor_mode=Disabled,auth_type=,roles=No-Role, [User Authenticated],audit_apt=UNKNOWN,spt=UNKNOWN,enf_profiles=[Deny Access Profile],timestamp=2024-01-04 11:39:52.539+01",
        "policy-server-session",
    ),
]


@pytest.mark.addons("aruba")
@pytest.mark.parametrize("event", test_data_cppm_classes)
def test_aruba_clearpass_class(
    record_property,  setup_splunk, setup_sc4s, get_host_key, event
):
    msg, sc4s_class = event
    host = "aruba-cp-" + get_host_key

    dt = datetime.datetime.now(datetime.timezone.utc)
    _, bsd, _, date, _, _, epoch = time_operations(dt)

    aruba_time = dt.strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]
    epoch = epoch[:-3]

    mt = env.from_string(msg + "\n")
    message = mt.render(
        mark="<46>", bsd=bsd, host=host, date=date, aruba_time=aruba_time
    )

    sendsingle(message, setup_sc4s[0], setup_sc4s[1][514])

    st = env.from_string(
        'search _time={{ epoch }} index=netops host="{{ host }}" sourcetype="aruba:clearpass" sc4s_class={{sc4s_class}}'
    )
    search = st.render(epoch=epoch, host=host, sc4s_class=sc4s_class)

    result_count, _ = splunk_single(setup_splunk, search)

    record_property("host", host)
    record_property("resultCount", result_count)
    record_property("message", message)

    assert result_count == 1


# RFC5424 format in ClearPass 6.11 
test_data_rfc5424 = [
    (
        '<135>1 {{ isodate }} {{ host }} ClearPass 25639 120079-1-0 [timeQuality tzKnown="1"][origin swVersion="6.11.12.262976" software="PolicyManager" ip="10.0.0.1" enterpriseId="1.3.6.1.4.1.14823"][clearPass@14823 eventId="3057" Common.Auth-Type="" Common.NAS-Name="SW-01" Common.Service="IIG NAD Radius Tracking" Common.NAS-IP-Address="10.0.0.6" Common.Source="RADIUS" Common.Connection-Status="Unknown" Common.Enforcement-Profiles="[Allow Access Profile\\]" RADIUS.Auth-Source="Local:localhost" RADIUS.Session-Log-Timestamp="2026-09-22 06:04:23.724+00" Common.Login-Status="ACCEPT" Common.Roles="[Other\\], [User Authenticated\\]" CppmNode.CPPM-Node="10.0.0.1" Common.Request-Timestamp="2026-09-22 06:04:23.724+00" RADIUS.Auth-Method="PAP" Common.Session-Log-Timestamp="2026-09-22 06:04:23.722+00" Common.Username="radius-tracking-user" Common.Error-Code="0"]',
        "radius-session",
    ),
]


@pytest.mark.addons("aruba")
@pytest.mark.parametrize("event", test_data_rfc5424)
def test_aruba_clearpass_rfc5424(
    record_property, setup_splunk, setup_sc4s, get_host_key, event
):
    msg, sc4s_class = event
    host = "aruba-cp-" + get_host_key

    dt = datetime.datetime.now(datetime.timezone.utc)
    _, bsd, _, date, _, _, epoch = time_operations(dt)
    isodate = dt.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    epoch = epoch[:-3]

    mt = env.from_string(msg + "\n")
    message = mt.render(host=host, isodate=isodate)

    sendsingle(message, setup_sc4s[0], setup_sc4s[1][514])

    st = env.from_string(
        'search _time={{ epoch }} index=netops host="{{ host }}" sourcetype="aruba:clearpass" sc4s_class={{sc4s_class}}'
    )
    search = st.render(epoch=epoch, host=host, sc4s_class=sc4s_class)

    result_count, _ = splunk_single(setup_splunk, search)

    record_property("host", host)
    record_property("resultCount", result_count)
    record_property("message", message)

    assert result_count == 1


headerless_test_data = [
    "{{ aruba_time }} {{ host }} CPPM_Proc_Stats 174724 1 0 id=180816,process_id=21,cpu_usage=0,res_mem_usage=4796, virt_mem_usage=479392,timestamp=2026-11-05 09:52:07.418784+10:30,probe_id={{ probe_id }}",
]


@pytest.mark.addons("aruba")
@pytest.mark.parametrize("event", headerless_test_data)
def test_aruba_clearpass_headerless_standard(
    record_property, setup_splunk, setup_sc4s, get_host_key, event
):
    host = "aruba-cp-" + get_host_key
    probe_id = shortuuid.ShortUUID().random(length=12)

    dt = datetime.datetime.now(datetime.timezone.utc)
    aruba_time = dt.strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]

    mt = env.from_string(event + "\n")
    message = mt.render(
            aruba_time=aruba_time, host=host, probe_id=probe_id
        )
    sendsingle(message, setup_sc4s[0], setup_sc4s[1][514])

    st = env.from_string(
        'search earliest=-24h index=netops host="{{ host }}" '
        'sourcetype="aruba:clearpass" "probe_id={{ probe_id }}" '
        '"{{ aruba_time }} {{ host }} CPPM_Proc_Stats"'
    )
    search = st.render(host=host, probe_id=probe_id, aruba_time=aruba_time)
    result_count, _ = splunk_single(setup_splunk, search)

    record_property("host", host)
    record_property("resultCount", result_count)
    record_property("message", message)

    assert result_count == 1
