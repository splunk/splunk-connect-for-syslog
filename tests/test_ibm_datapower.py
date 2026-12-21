# Copyright 2019 Splunk, Inc.
#
# Use of this source code is governed by a BSD-2-clause-style
# license that can be found in the LICENSE-BSD2 file or at
# https://opensource.org/licenses/BSD-2-Clause

from jinja2 import Environment, select_autoescape

from .sendmessage import sendsingle
from .splunkutils import splunk_single
from .timeutils import time_operations
import datetime

import pytest

env = Environment(autoescape=select_autoescape(default_for_string=False))


testdata = [
    pytest.param(
        "{{ mark }}{{ bsd }} {{ host }} [APIGWTEBN][0x88c00002][apigw][error] "
        "source-https(APIGWTEBN_https_443): trans(3168147)[11.11.11.16]: "
        "The request URL 'https://11.11.11.11/' is not routed to any API collection.",
        "apigw",
        id="apigw",
    ),
    pytest.param(
        "{{ mark }}{{ bsd }} {{ host }} "
        "[INTERNAL-APIC][0x8580005c][gatewayscript-user][error] "
        'apigw(INTERNAL-APIC): decryptedValue = <?xml version="1.0" encoding="utf-8"?>'
        '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">'
        "<soap:Body/></soap:Envelope>",
        "gatewayscript-user",
        id="hyphenated-gateway-script",
    ),
    pytest.param(
        "{{ mark }}{{ bsd }} {{ host }} [0x88c001e1][apigw][info] "
        "apigw(INTERNAL-APIC): trans(123456789)[request][192.0.2.10] "
        "gtid(0123456789abcdef01234567): #^R6^A1:example-org^A2:example-catalog",
        "apigw",
        id="apigw-without-domain-prefix",
    ),
    pytest.param(
        "{{ mark }}{{ bsd }} {{ host }} [][evtlog][warn] Queue overflow: 9 events lost",
        "evtlog",
        id="evtlog-queue-overflow",
    ),
    pytest.param(
        "{{ mark }}{{ bsd }} {{ host }} [][evtlog][info] Message sent",
        "evtlog",
        id="evtlog-message-sent",
    ),
]


@pytest.mark.parametrize(("event", "category"), testdata)
@pytest.mark.addons("ibm")
def test_ibm_datapower(
    record_property, get_host_key, setup_splunk, setup_sc4s, event, category
):
    host = get_host_key

    dt = datetime.datetime.now(datetime.timezone.utc)
    _, bsd, _, _, _, _, epoch = time_operations(dt)

    # Tune time functions
    epoch = epoch[:-7]

    mt = env.from_string(event + "\n")
    message = mt.render(mark="<166>", bsd=bsd, host=host)

    sendsingle(message, setup_sc4s[0], setup_sc4s[1][514])

    st = env.from_string(
        'search index=infraops _time={{ epoch }} sourcetype="ibm:datapower:{{ category }}" (host="{{ host }}" OR "{{ host }}")'
    )
    search = st.render(epoch=epoch, host=host, category=category)

    result_count, _ = splunk_single(setup_splunk, search)

    record_property("host", host)
    record_property("resultCount", result_count)
    record_property("message", message)

    assert result_count == 1
