This project contains an example of the suggested pipeline working with dummy data.

One container should produce dummy data and source them to an MQTT broker that will run locally on my local netwrok.

A second container will read those data, transform them an insert them at a PgSQL table that runs locally on my computer.
- The transformation will include, label corrections and timestamp assigment.

There will be test containers to ensure that everything is running smoothly.

pipenv should be used as well
