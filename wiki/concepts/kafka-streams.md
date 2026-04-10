---
explored: false
confidence: low
wiki_role: article
---

# Kafka Streams

Kafka Streams is a client library for building applications and microservices where the input and output data are stored in Kafka clusters. It enables stream processing without requiring a separate processing cluster.

## Core Concept

Unlike traditional stream processing systems that require their own clusters (like Apache Storm or Apache Flink), Kafka Streams is designed as a client library that embeds directly into your applications. This architectural choice simplifies deployment and operations by eliminating the need to manage a separate processing infrastructure.

## Key Characteristics

- **Client library approach**: Runs as part of your application, not as a separate service
- **No separate cluster**: Leverages existing Kafka infrastructure for both storage and coordination
- **Microservices-friendly**: Natural fit for microservice architectures where each service processes its own streams
- **Fault tolerance**: Built-in exactly-once processing semantics and state management

## Applications

- Real-time analytics and monitoring
- Event-driven microservices
- Data transformation and enrichment pipelines
- Stream-table joins and aggregations

## Architecture Benefits

The embedded nature of Kafka Streams eliminates operational complexity while maintaining the scalability and fault tolerance expected from stream processing systems. Applications can be deployed and scaled independently, with Kafka handling the underlying coordination and data durability.

## See Also

- Stream processing patterns
- Event-driven architecture
- Microservices coordination