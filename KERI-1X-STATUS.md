# Running this watcher against a KERI 1.x stack

Where the branch stands, and what the remaining piece is. Measured against
`weboftrust/keri:1.1.26` witnesses and a KERIA on keri 1.2.12.

## Working

Upstream tracks keripy master, which is the 2.x line, and declares protocol version 2.0.
`kericompat` adapts the four differences (Komer's dataclass keyword, `getTopItemIter` vs
`getItemIter`, the `version`/`pvrsn` arguments, CESR-native `kind`) and detects which line is
installed, so the same source runs on either.

With that, against a 1.x stack the watcher boots, registers an AID, resolves its OOBI, builds
the KEL, launches a sentinel, discovers the observed AID's witnesses and fills in
`GET /watchers/{eid}/status`.

The query itself was witness-hk specific: `GET /ksn`, which a keripy witness answers with 404.
It is still tried first, and on a 404 the watcher now sends a signed `ksn` query instead, which
every witness understands and accepts.

## The remaining piece

The reply never arrives, and the reason is not the query.

A keripy witness answers a `qry` asynchronously. Only route `mbx` gets an event stream back;
every other route gets 204 and nothing, so the reply is forwarded rather than returned.
`forwarding.forward()` stores it only when the witness is one of the recipient's mailboxes:

```python
owits = oset(ends.keys())
if self.mbx and owits.intersection(hab.prefixes):
    self.mbx.storeMsg(topic=f"{recp}/{topic}", msg=msg)
```

This watcher's own AID is created with no witnesses, and a witness will not act for an AID it
does not witness. The same rule is visible in the OOBI endpoint, which is the cheapest way to
see it:

```python
elif match := owits.intersection(self.hby.prefixes):   # we are a witness for it
    ...
else:
    rep.status = falcon.HTTP_NOT_ACCEPTABLE            # 406
```

Measured, same witness, same client:

| AID | witnessed by it | OOBI |
| --- | --- | --- |
| watcher's own | no | 406 |
| any KERIA-issued AID | yes | 200 |
| a test AID created with `wits=[thatWitness]` | yes | 200, 597 bytes |

So the fix is that the watcher's AID has to be witnessed by the witnesses it intends to query,
which is how a KERIA agent receives anything. That is a change to how the watcher is
provisioned, not another compatibility shim: it needs a witness set to be configured, and
receipting at startup.

Ruled out along the way, each with a measurement rather than a guess: the wait being too short
(10s and 30s behave the same), the witness declining for want of receipts on the observed AID
(it holds 6 against a toad of 3), and `makeEndRole` failing on a non-transferable AID (it
returns 418 bytes; an earlier zero reading was `psr.parse` draining the bytearray).

Anything already using witness-hk is unaffected: the `/ksn` path is unchanged and still tried
first.
