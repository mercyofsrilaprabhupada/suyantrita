# Suyantrita: app releases

Suyantrita is a free Android app for students: hourly time log, day, week and month reports, sleep, phone lock, app limits, focus reading, and a library of Śrīla Prabhupāda's books, lectures, letters and conversations, biographies, pastimes, recordings and kirtans.

**Install:** open [Suyantrita.apk](https://github.com/mercyofsrilaprabhupada/suyantrita/releases/latest/download/Suyantrita.apk) on an Android phone (Android 7 or newer).

The app looks here for a newer version each time it is opened.

## To send out an update

1. Write what is new in `notes.txt`, one point per line.
2. Replace `Suyantrita.apk` with the new signed file. Its version number must be higher than before.

The rest is automatic. If the file is wrong, unsigned or older, nothing is published and the Actions page says why.

Never put the signing key or its password in this repository.

## Library files

The branch `library` and the release `library-1` hold one zip per work. The app checks each file before it is used.

## Kirtans

`listen.json` holds the approved kirtans. Phones read it by themselves, so a new kirtan needs no new version of the app. To add one, put `["Title", "channel/track-name", list number, []]` in `tracks`. The list numbers count from 0 in the order of `lists`. Only SoundCloud links work.

## Copyright and terms

All copyrights belong to the respective authors and publishers, and to the Bhaktivedanta Book Trust (BBT). Kirtans belong to their singers and channels.

This app is free, non-profit and for education only. Nobody may sell it, or charge money for it or for anything in it, now or in the future.

*Made with love for Śrīla Prabhupāda*
