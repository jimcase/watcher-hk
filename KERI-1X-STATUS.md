# Running this watcher against a KERI 1.x stack

Upstream tracks keripy master, which is the 2.x line, and declares protocol version 2.0. This
branch runs against a 1.x stack as well, and was measured against `weboftrust/keri:1.1.26`
witnesses with a KERIA on keri 1.2.12.

```
responsive_witnesses: 5
states = {'even': 5, 'ahead': 0, 'behind': 0, 'duplicitous': 0, 'unresponsive': 1}
```

That is the observed AID's own witnesses answering a key state query and being classified.
Before this branch the same stack gave six unresponsive.

## What the two lines disagree about

`kericompat` adapts four differences and detects which keri is installed, so the same source
runs on either line rather than being pinned to one.

| | 1.x | 2.x |
| --- | --- | --- |
| `Komer`'s dataclass argument | `schema=` | `klas=` |
| iterate a key prefix | `getItemIter` | `getTopItemIter` |
| `version=` / `pvrsn=` | absent, 1.x speaks v1 only | accepted |
| `kind=Kinds.cesr` | absent, KELs are JSON | accepted |

## Asking a witness that is not witness-hk

`GET /ksn` is a witness-hk route and a keripy witness answers it with 404. It is still tried
first, so nothing changes for witness-hk, and on a 404 the watcher sends a signed `ksn` query
instead, which every witness understands.

That reply is not returned on the same connection. Only a `qry` with route `mbx` gets an event
stream back; every other route gets 204 and the answer is forwarded, so each sentinel also
polls the mailboxes of the witnesses it queries.

## Why the watcher needs witnesses of its own

Forwarding is conditional. `forwarding.forward()` stores a message only when the witness is
itself one of the recipient's mailboxes:

```python
owits = oset(ends.keys())
if self.mbx and owits.intersection(hab.prefixes):
    self.mbx.storeMsg(topic=f"{recp}/{topic}", msg=msg)
```

A witness will not act for an AID it does not witness. The same rule shows in the OOBI
endpoint, which is the cheapest place to observe it: it answers 406, "not allowed to respond",
for any AID outside its own and the ones it witnesses.

So `wits` in the config is not a preference. Without it the watcher asks questions nobody can
answer. Three things follow from adding it:

- **The AID becomes transferable.** A non-transferable one cannot carry witnesses at all; keri
  rejects the inception with a `ValidationError`. Configure witnesses and it is transferable,
  leave them out and nothing changes.
- **The config is actually read.** `Configer` needs `reopen` to open the file and the same
  `base` as the rest of the process. With neither, `.get()` returned `{}` and every setting,
  `curls` included, fell back to its default in silence. This is why the watcher used to
  advertise `0.0.0.0` instead of its configured URL.
- **The OOBIs are resolved before receipting.** `Habery` queues `iurls` and nothing resolves
  them on its own, and asking for receipts before the witness endpoints are known raises
  `ConfigurationError` and takes the watcher down with it.

## Measured, not assumed

Each of these was checked rather than reasoned about, and two corrected an earlier guess:

| Suspected | Result |
| --- | --- |
| the wait for the reply was too short | 10s and 30s behave the same |
| the witness declines for want of receipts | it holds 6 against a toad of 3 |
| `makeEndRole` fails on a non-transferable AID | it returns 418 bytes; an earlier zero was `psr.parse` draining the bytearray |
| a 406 OOBI means the endpoint was not stored | it means "I do not witness this AID" |
