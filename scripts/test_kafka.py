from confluent_kafka.admin import AdminClient

from config.settings import KAFKA_BOOTSTRAP_SERVERS
from config.settings import KAFKA_TOPICS


admin = AdminClient({
    "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS
})

metadata = admin.list_topics(timeout=10)

print("Kafka connection successful!")
print("Cluster ID:", metadata.cluster_id)

print("\nAvailable brokers:")

for broker in metadata.brokers.values():
    print(
        f"Broker {broker.id}: "
        f"{broker.host}:{broker.port}"
    )

print("\nDataNexus topics:")

for topic in KAFKA_TOPICS.values():

    assert topic in metadata.topics, (
        f"Missing topic: {topic}"
    )

    info = metadata.topics[topic]

    print(
        f"{topic}: "
        f"{len(info.partitions)} partitions"
    )

print("\nKafka connectivity test passed!")
