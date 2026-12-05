Everything you need is already in your **attack box** — the Kali desktop that opens in your
browser. You do not install anything, and you do not configure any proxy settings by hand:
the box's Firefox is already set up to send traffic for your lab machine through Burp.

## Open Burp

In the attack box, open **Burp Suite**. The first time it opens it asks a couple of
start-up questions — accept the defaults:

1. It offers **Temporary project** — that is what you want for a lab. Click **Next**.
2. It offers **Use Burp defaults**. Click **Start Burp**.

Burp takes a few seconds to load (it is a large Java program) and then shows its main window
with a row of tabs along the top: **Dashboard, Target, Proxy, Intruder, Repeater**, and more.

## How traffic reaches Burp

In your attack box, the lab machine always answers to the name **`target`**. The box's
Firefox is configured so that anything you send to `target` is routed through Burp's proxy
(which listens on `127.0.0.1:8080`), while everything else goes straight out. You do not
have to change a single setting.

That means the normal way to work is:

1. **Open Burp first** and wait for its window.
2. **Then open Firefox** in the box and visit `http://target/`.

The order matters: if Burp is not running yet, Firefox notices within a second and sends
the traffic directly, so you would see nothing in Burp. Open Burp, then browse.

> If a lab has no "Start machine" yet, start it from the lab page first. `target` only
> exists once your machine is running.

## A quick check

With Burp open, go to the **Proxy** tab, then its **HTTP history** sub-tab. Open Firefox and
load `http://target/`. Within a moment, a row appears in HTTP history: the `GET /` request
and the server's `200` response. If you see it, the whole chain works — browser to Burp to
machine and back.

Leave HTTP history open while you work. It is a running record of everything the browser has
asked for, and you will keep coming back to it to grab a request and study it.
