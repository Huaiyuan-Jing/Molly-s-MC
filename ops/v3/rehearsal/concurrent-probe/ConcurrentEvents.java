package molly.concurrent;

import com.mojang.authlib.GameProfile;
import com.mojang.logging.LogUtils;
import java.util.*;
import net.minecraft.commands.Commands;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.smileycorp.hordes.hordeevent.capability.*;

/** Isolated upper-load scenario: independent owners without clients or nearby-player scaling. */
@Mod("molly_concurrent_probe")
public class ConcurrentEvents {
    private final List<FakePlayer> actors = new ArrayList<>();
    private final List<HordeEvent> raids = new ArrayList<>();
    private final Set<UUID> old = new HashSet<>(), seen = new HashSet<>();
    private static final ResourceLocation RANGE = ResourceLocation.fromNamespaceAndPath("hordes","horde_range");
    private int age, peak, allPeak, hordePeak, end;

    public ConcurrentEvents() {
        NeoForge.EVENT_BUS.addListener(this::commands);
        NeoForge.EVENT_BUS.addListener(this::tick);
    }
    private void commands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("raidload3").requires(s -> s.hasPermission(4))
            .executes(ctx -> {
                var src = ctx.getSource(); var world = src.getLevel(); var pos = src.getPosition();
                if (!actors.isEmpty()) return 0;
                age=peak=allPeak=hordePeak=end=0; old.clear(); seen.clear();
                measure(src.getServer(),true);
                for (int i=0;i<3;i++) {
                    var p = new FakePlayer(world,new GameProfile(UUID.randomUUID(),"RaidFixture"+i));
                    p.setPos(pos.x+i,pos.y,pos.z);
                    var raid = HordeSavedData.getData(world).getEvent(p);
                    raid.tryStartEvent(p,2400,true);
                    actors.add(p); raids.add(raid);
                }
                LogUtils.getLogger().info("RL3 begin active={} tick={}",active(),world.getGameTime());
                return 1;
            }));
    }
    private long active() { return raids.stream().filter(HordeEvent::isActive).count(); }
    private int measure(MinecraftServer server,boolean baseline) {
        int all=0,current=0,marked=0;
        for (var world:server.getAllLevels()) for (var e:world.getAllEntities()) {
            all++; var id=e.getUUID();
            if (e instanceof Mob m && m.getAttribute(Attributes.FOLLOW_RANGE)!=null &&
                m.getAttribute(Attributes.FOLLOW_RANGE).getModifier(RANGE)!=null) {
                marked++;
                if (baseline) old.add(id); else if (!old.contains(id)) seen.add(id);
            }
            if (seen.contains(id)) current++;
        }
        allPeak=Math.max(allPeak,all); peak=Math.max(peak,current); hordePeak=Math.max(hordePeak,marked);
        return current;
    }
    private void tick(ServerTickEvent.Post event) {
        if (actors.isEmpty()) return;
        age++;
        for (int i=0;i<3;i++) if (raids.get(i).isActive()) raids.get(i).update(actors.get(i));
        int current=measure(event.getServer(),false);
        if (age==2400) end=current;
        if (age==1 || age%600==0 || age==2460)
            LogUtils.getLogger().info("RL3 age={} active={} seen={} current={} raidPeak={} markedPeak={} allPeak={} endResidual={} spawnData={}",
                age,active(),seen.size(),current,peak,hordePeak,allPeak,end,raids.stream().filter(r->r.getSpawnData()!=null).count());
        if (age==2460) { actors.clear(); raids.clear(); }
    }
}
