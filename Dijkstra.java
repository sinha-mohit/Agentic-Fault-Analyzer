
import java.util.*;

class Edge {
    int to;
    int weight;

    Edge(int to, int weight) {
        this.to = to;
        this.weight = weight;
    }
}

class Node implements Comparable<Node> {
    int vertex;
    int distance;

    Node(int vertex, int distance) {
        this.vertex = vertex;
        this.distance = distance;
    }

    @Override
    public int compareTo(Node other) {
        return Integer.compare(this.distance, other.distance);
    }
}

public class Dijkstra {

    public static void dijkstra(int startVertex, int numVertices, List<List<Edge>> adj) {
        // Distance array to store the shortest distance from startVertex to all other vertices
        int[] dist = new int[numVertices];
        Arrays.fill(dist, Integer.MAX_VALUE);
        dist[startVertex] = 0;

        // Priority queue to store vertices to visit, ordered by distance
        PriorityQueue<Node> pq = new PriorityQueue<>();
        pq.add(new Node(startVertex, 0));

        while (!pq.isEmpty()) {
            Node currentNode = pq.poll();
            int u = currentNode.vertex;

            // If the extracted vertex has a distance greater than already found, skip it
            if (currentNode.distance > dist[u]) {
                continue;
            }

            // Iterate over all adjacent vertices of the extracted vertex u
            for (Edge edge : adj.get(u)) {
                int v = edge.to;
                int weight = edge.weight;

                // If a shorter path to v is found through u
                if (dist[u] != Integer.MAX_VALUE && dist[u] + weight < dist[v]) {
                    dist[v] = dist[u] + weight;
                    pq.add(new Node(v, dist[v]));
                }
            }
        }

        // Print the shortest distances from the start vertex
        System.out.println("Shortest distances from vertex " + startVertex + ":");
        for (int i = 0; i < numVertices; i++) {
            System.out.println("Vertex " + i + ": " + dist[i]);
        }
    }

    public static void main(String[] args) {
        int numVertices = 5;
        List<List<Edge>> adj = new ArrayList<>(numVertices);
        for (int i = 0; i < numVertices; i++) {
            adj.add(new ArrayList<>());
        }

        // Example graph edges:
        // addEdge(from, to, weight)
        adj.get(0).add(new Edge(1, 9));
        adj.get(0).add(new Edge(2, 6));
        adj.get(0).add(new Edge(3, 5));
        adj.get(0).add(new Edge(4, 3));

        adj.get(2).add(new Edge(1, 2));
        adj.get(2).add(new Edge(3, 4));

        int startVertex = 0;
        dijkstra(startVertex, numVertices, adj);
    }
}
