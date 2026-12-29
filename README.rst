======
bzoing
======

.. image:: https://snapcraft.io/bzoing/badge.svg
  :target: https://snapcraft.io/bzoing
  :alt: Snap Status

.. image:: /bzoingdemo.png
      :alt: bzoing demo


Bzoing provides a simple way to create task reminder alarms on your Gnu/Linux
desktop using Python and Gtk4.

To use Bzoing you must:

Install snapd if you don't already have it. (try snap --help)

Install bzoing
--------------

.. code-block:: console

      $ sudo snap install bzoing

start bzoing
------------

You can search for bzoing on your desktop, you should see the bzoing icon.
Just click it.

If you wish you can also start bzoing from a terminal with:

.. code-block:: console

      $ bzoing

You should see a yellow bell on your system tray. Click it to start using bzoing.

At startup, overdue reminders with notifications enabled are shown as silent
desktop notifications. All overdue reminders are available in Past Tasks.

Connect the required interfaces
-------------------------------

To allow alarms to play sound, connect the pulseaudio interface:

.. code-block:: console

      $ sudo snap connect bzoing:pulseaudio :pulseaudio

The unity7 interface (needed for the system tray) is connected
automatically; no other plugs require manual action.
