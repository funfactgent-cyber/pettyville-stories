from storybot import poster
import json
def t(n): return poster.call('query($n:String!){__type(name:$n){kind fields{name type{name kind ofType{name kind ofType{name}}}} inputFields{name type{name kind ofType{name}}} enumValues{name}}}',{"n":n})["__type"]
try:
    for n in ("PostMetric","PostInput","PostMetricType","MetricType"):
        print(n,json.dumps(t(n))[:1500])
except Exception as e: print("introspection:",e)
for v in json.load(open("state/posted.json")).values():
    for s,i in v.items():
        if s=="youtube": continue
        try: print(s,json.dumps(poster.call('query($i:PostInput!){post(input:$i){id status sentAt metricsUpdatedAt metrics{__typename name type value}}}',{"i":{"id":i}})))
        except Exception as e: print(s,e)
