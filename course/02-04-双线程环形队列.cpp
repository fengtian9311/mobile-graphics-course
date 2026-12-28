// C++17. Single producer, single consumer. One slot is reserved.
#include <array>
#include <atomic>
#include <cstdint>
#include <iostream>
#include <thread>

template<std::size_t N>
bool run(std::uint32_t count) {
    static_assert(N >= 2 && (N & (N - 1)) == 0);
    struct Item { std::uint32_t id, check; };
    std::array<Item,N> data{};
    std::atomic<std::size_t> head{0}, tail{0};
    bool ok=true;
    std::thread producer([&] {
        std::size_t h=0;
        for (std::uint32_t i=0; i<count; ++i) {
            auto next=(h+1)&(N-1);
            while (next==tail.load(std::memory_order_acquire))
                std::this_thread::yield();
            data[h]={i,i^0xa55aa55au};
            head.store(next,std::memory_order_release);
            h=next;
        }
    });
    std::size_t t=0;
    for (std::uint32_t i=0; i<count; ++i) {
        while (t==head.load(std::memory_order_acquire))
            std::this_thread::yield();
        Item item=data[t];
        if (item.id!=i || item.check!=(i^0xa55aa55au)) ok=false;
        t=(t+1)&(N-1);
        tail.store(t,std::memory_order_release);
    }
    producer.join();
    ok=ok && head.load()==tail.load() && t==(count&(N-1));
    std::cout<<"N="<<N<<" count="<<count<<" final="<<t<<(ok?" PASS":" FAIL")<<'\n';
    return ok;
}

int main() {
    return run<2>(10001) && run<8>(100003) && run<1024>(1000003) ? 0 : 1;
}
